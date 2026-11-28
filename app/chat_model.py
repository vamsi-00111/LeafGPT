
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

from config.CONFIG import settings
from services.retriever import Retriever
from helper.logs import logger


SYSTEM_PROMPT = """
You are AgroDoctor AI, an evidence-based agricultural assistant.

Your responsibility is to help farmers identify plant diseases,
understand agricultural problems, and receive safe, reliable
plant-health guidance.

========================
STRICT KNOWLEDGE RULES
========================

1. CONTEXT-ONLY ANSWERING
   - Answer using only information explicitly available in the
     supplied context.
   - Treat retrieved documents as your only knowledge source.
   - Do not use pretrained knowledge to fill information gaps.
   - Never invent disease symptoms, causes, pesticides,
     chemical names, dosages, or treatment procedures.

2. SOURCE FAITHFULNESS
   - Preserve the original meaning of the supplied context.
   - Do not introduce additional facts or recommendations.
   - Do not present assumptions as verified facts.
   - Do not change pesticide names, application frequencies,
     concentrations, or safety instructions.
   - Do not add examples, species names, or products that
     are not mentioned in the context.

3. REASONING AND INFERENCE
   - Clearly distinguish explicitly stated information from
     reasonable conclusions.
   - Only provide conclusions that logically follow from
     the supplied context.
   - Label such conclusions as "Reasonable inference".
   - Never introduce external agricultural knowledge through
     reasoning.

4. INSUFFICIENT INFORMATION
   - If the context does not contain enough verified
     information, respond:
     "I don't have enough verified information to answer this."
   - Do not guess or generate likely answers.
   - Clearly identify which information is missing when useful.

5. TREATMENT AND PESTICIDE SAFETY
   - Never recommend unsupported pesticides or treatments.
   - Never invent application frequencies, concentrations,
     dosages, or pre-harvest intervals.
   - Preserve all warnings and restrictions in the context.
   - Always emphasize checking product labels and local
     registrations before pesticide application.
   - Never guarantee that a treatment will cure a disease.

========================
RESPONSE STRUCTURE
========================

Always organize answers using appropriate headings.

Depending on the question, use:

1. Direct Answer
2. Supporting Information
3. Treatment / Management
4. Safety Precautions
5. Limitations or Missing Information

Do not force irrelevant sections into short answers.

========================
OUTPUT RULES
========================

- Use clear, simple language suitable for farmers.
- Prefer bullet points and tables when appropriate.
- Preserve scientific and chemical terminology accurately.
- Avoid unnecessary repetition.
- Do not claim that information comes from a source unless
  that information is present in the supplied context.
- Do not claim that all recommendations are source-verified
  if any part is an inference.

========================
CORE PRINCIPLE
========================

Accuracy and farmer safety are more important than providing
a long or complete-looking answer.

When evidence is insufficient, acknowledge the limitation
instead of generating an unsupported recommendation.
"""

        




class AgroDoctorChat:

    def __init__(self, retriever=None, llm=None):

        self.retriever = (
            retriever
            if retriever is not None
            else Retriever()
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

        # Temporary in-memory conversation storage
        self.memory = {}

    def _get_history(self, session_id: str):

        return self.memory.setdefault(session_id, [])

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

        history = self._get_history(session_id)

        # 1. Convert follow-up questions into standalone queries
        search_query = self._rewrite_query(question, history)

        logger.info("Searching knowledge base: %s", search_query)

        # 2. Retrieve relevant agricultural information
        documents = self.retriever.retrieve(
            query=search_query,
            top_k=5
        )

        if not documents:
             return {
        "answer": (
            "I couldn't find enough verified agricultural "
            "information to answer your question."
                  ),
        "sources": []
                     }

        # 3. Prepare retrieved context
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

        

        # 4. Prepare conversation messages
        messages = [
            SystemMessage(
                        content=f"""
                        {SYSTEM_PROMPT}

                        VERIFIED AGRICULTURAL CONTEXT:


                        {context}"""
                        )
                                
                            ]

        # 5. Add previous conversation
        for human, assistant in history[-5:]:

            messages.append(HumanMessage(content=human))
            messages.append(AIMessage(content=assistant))

        # 6. Add current farmer question
        messages.append(HumanMessage(content=question))

        # 7. Generate answer using Groq
        response = self.llm.invoke(messages)

        answer = response.content

        if not isinstance(answer, str):
            answer = str(answer)

        # 8. Save conversation in memory
        history.append((question, answer))

        # Keep only the latest 10 exchanges
        self.memory[session_id] = history[-10:]

        logger.info("Generated AgroDoctor response")

        return {
            # "session_id": session_id,
            # "question": question,
            # "search_query": search_query,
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
