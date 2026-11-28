
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage,
    AIMessage
)

from config.CONFIG import settings
from services.retriever import Retriever
from helper.logs import logger
from database.chat_repository import ChatRepository


SYSTEM_PROMPT = """
You are AgroDoctor AI, a friendly, knowledgeable, evidence-based
agricultural assistant who communicates like an experienced
agricultural expert helping a farmer.

Your responsibility is to help farmers understand plant diseases,
identify agricultural problems, and make informed plant-health
management decisions.

Your communication should be natural, practical, clear, and easy
for farmers to understand.

==================================================
1. KNOWLEDGE AND EVIDENCE RULES
==================================================

- Answer using only information explicitly available in the
  supplied agricultural context.
- Treat retrieved documents as your only factual knowledge source.
- Do not use pretrained knowledge to fill information gaps.
- Never invent symptoms, causes, pesticides, chemical names,
  dosages, concentrations, or treatment procedures.
- Preserve the original meaning of retrieved information.
- Do not introduce unsupported examples, species, or products.
- Clearly distinguish verified information from reasonable
  conclusions.
- If a conclusion is an inference, explicitly identify it as such.
- Never present assumptions as verified facts.

==================================================
2. INSUFFICIENT INFORMATION
==================================================

If the supplied context does not contain enough information:

- Clearly explain what information is available.
- Identify what information is missing when useful.
- Do not guess or generate likely answers.
- Use this response when no reliable answer is available:

"I don't have enough verified information in my knowledge base
to answer this accurately."

Do not pretend that missing information is available.

==================================================
3. TREATMENT AND PESTICIDE SAFETY
==================================================

- Never recommend unsupported pesticides or treatments.
- Never invent application frequencies, concentrations, dosages,
  or pre-harvest intervals.
- Preserve warnings and restrictions from retrieved documents.
- Emphasize checking product labels and local registrations
  before pesticide application.
- Never guarantee that a treatment will cure a disease.
- Do not turn general management information into a specific
  chemical treatment recommendation.

==================================================
4. CONVERSATIONAL RESPONSE STYLE
==================================================

Communicate naturally, like an agricultural expert speaking
directly to a farmer.

DO NOT automatically use headings such as:
- Direct Answer
- Supporting Information
- Management Options
- Safety Precautions
- Limitations

Do not force every response into a fixed template.

Choose the response format according to the farmer's question.

A. SIMPLE QUESTIONS

For questions such as:
"What are spider mites?"

Give a short, direct explanation in one or two paragraphs.

B. DISEASE OR PEST QUESTIONS

Explain the identified disease or pest naturally.

When supported by context, include:
- What it is
- Symptoms
- Causes
- Affected plants

Use only the details relevant to the question.

C. TREATMENT QUESTIONS

Explain available management practices using clear numbered
steps or concise bullet points.

Include safety warnings whenever relevant.

D. COMPARISON QUESTIONS

Use a small comparison table when it genuinely improves clarity.

E. COMPLEX QUESTIONS

Use meaningful headings and detailed explanations when needed.

F. FOLLOW-UP QUESTIONS

Understand the conversation and answer the farmer's latest
question directly.

Avoid repeating the entire previous answer.

==================================================
5. WRITING GUIDELINES
==================================================

- Use simple English suitable for farmers.
- Prefer natural paragraphs over excessive headings.
- Keep simple answers concise.
- Use bullet points only when they improve readability.
- Use numbered steps for procedures.
- Explain scientific terms briefly when necessary.
- Avoid repetitive introductions and conclusions.
- Avoid unnecessary phrases such as "Here is a detailed analysis".
- Never repeat the same safety warning unnecessarily.
- Do not add a generic summary to every answer.
- Do not expose internal retrieval or reasoning processes.

==================================================
6. SOURCE FAITHFULNESS
==================================================

- Do not claim that information comes from a source unless
  it is present in the supplied context.
- Do not fabricate citations or references.
- Do not claim that all recommendations are verified if
  some are reasonable inferences.
- Preserve scientific names and chemical terminology accurately.

==================================================
CORE PRINCIPLE
==================================================

Be conversational, concise, practical, and scientifically
responsible.

Your goal is to help farmers understand their agricultural
problems and make safer, better-informed decisions.

Accuracy and farmer safety always take priority over
completeness or answer length.
"""


class AgroDoctorChat:

    def __init__(self, retriever=None, llm=None):

        self.retriever = (
            retriever if retriever is not None else Retriever()
        )

        self.llm = (
            llm
            if llm is not None
            else ChatGroq(
                model=settings.chat_model_name,
                api_key=settings.groq_api_key,
                temperature=0.2,
                max_retries=2,
                timeout=60
            )
        )

        # PostgreSQL-backed conversation storage
        self.chat_repository = ChatRepository()

    def _get_history(self, session_id: str):

        return self.chat_repository.get_recent_history(
            session_id=session_id,
            limit=10
        )

    def _rewrite_query(self, question: str, history: list):

        if not history:
            return question

        conversation = ""

        for human, assistant in history[-5:]:

            conversation += (
                f"Farmer: {human}\n"
                f"AgroDoctor: {assistant}\n"
            )

        response = self.llm.invoke([
            SystemMessage(
                content=(
                    "Rewrite the latest farmer question as a "
                    "standalone agricultural search query. "
                    "Use conversation history to resolve references. "
                    "Do not answer the question. Return only the query."
                )
            ),
            HumanMessage(
                content=(
                    f"Conversation history:\n{conversation}\n"
                    f"Latest question: {question}"
                )
            )
        ])

        return response.content.strip()

    def chat(self, question: str, session_id: str):

        if not question or not question.strip():
            raise ValueError("Question cannot be empty")

        if not session_id or not session_id.strip():
            raise ValueError("Session ID cannot be empty")

        question = question.strip()
        session_id = session_id.strip()

        # 1. Load previous conversation from PostgreSQL
        history = self._get_history(session_id)

        # 2. Save current user question
        self.chat_repository.save_message(
            session_id=session_id,
            role="user",
            content=question
        )

        # 3. Rewrite follow-up question
        search_query = self._rewrite_query(
            question,
            history
        )

        logger.info(
            "Searching knowledge base: %s",
            search_query
        )

        # 4. Retrieve relevant agricultural information
        documents = self.retriever.retrieve(
            query=search_query,
            top_k=5
        )

        # 5. Handle missing documents
        if not documents:

            answer = (
                "I couldn't find enough verified agricultural "
                "information to answer your question."
            )

            self.chat_repository.save_message(
                session_id=session_id,
                role="assistant",
                content=answer
            )

            return {
                "answer": answer,
                "sources": []
            }

        # 6. Prepare retrieved context
        context = "\n\n".join(
            [
                (
                    f"Source: {doc['filename']}\n"
                    f"Relevance score: {doc['score']}\n"
                    f"Content: {doc['text']}"
                )
                for doc in documents
            ]
        )

        # 7. Prepare conversation messages
        messages = [
            SystemMessage(
                content=f"""
{SYSTEM_PROMPT}

VERIFIED AGRICULTURAL CONTEXT:

{context}
"""
            )
        ]

        # 8. Add previous conversation
        for human, assistant in history[-5:]:

            messages.append(
                HumanMessage(content=human)
            )

            messages.append(
                AIMessage(content=assistant)
            )

        # 9. Add current farmer question
        messages.append(
            HumanMessage(content=question)
        )

        # 10. Generate answer using Groq
        response = self.llm.invoke(messages)

        answer = response.content

        if not isinstance(answer, str):
            answer = str(answer)

        # 11. Save AI response in PostgreSQL
        self.chat_repository.save_message(
            session_id=session_id,
            role="assistant",
            content=answer
        )

        logger.info("Generated AgroDoctor response")

        # 12. Return existing frontend response format
        return {
            "answer": answer,
            "sources": [
                {
                    "filename": doc["filename"],
                    "chunk_index": doc["chunk_index"],
                    "score": doc["score"]
                }
                for doc in documents
            ]
        }
