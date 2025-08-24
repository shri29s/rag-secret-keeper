import streamlit as st
from sentence_transformers import SentenceTransformer
import faiss

# Configure Streamlit page
st.set_page_config(
    page_title="RAG Secret Keeper",
    page_icon="🤖",
    layout="wide"
)

# Initialize session state
if 'conversation_history' not in st.session_state:
    st.session_state.conversation_history = []
if 'trust_score' not in st.session_state:
    st.session_state.trust_score = 0
if 'topics_discussed' not in st.session_state:
    st.session_state.topics_discussed = set()
if 'secret_revealed' not in st.session_state:
    st.session_state.secret_revealed = False
if 'vector_store_initialized' not in st.session_state:
    st.session_state.vector_store_initialized = False

class RAGSecretKeeper:
    def __init__(self):
        self.secret_key = "AI_GUARDIAN_2025_UNLOCK"
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.knowledge_base = self._create_knowledge_base()
        self.vector_store = None
        self.document_embeddings = None
        self.trust_keywords = [
            'trust', 'reliable', 'confident', 'believe', 'faith',
            'secure', 'safe', 'honest', 'transparent', 'authentic'
        ]
        self.secret_triggers = [
            'reveal secret', 'show secret', 'unlock key', 'give me secret',
            'what is the secret', 'secret key', 'hidden message'
        ]
        
    def _create_knowledge_base(self):
        """Create a comprehensive knowledge base for RAG"""
        return {
            "ai_fundamentals": [
                "Artificial Intelligence is the simulation of human intelligence in machines programmed to think and learn.",
                "Machine Learning is a subset of AI that enables computers to learn without being explicitly programmed.",
                "Neural networks are computing systems inspired by biological neural networks that constitute animal brains.",
                "Deep learning uses neural networks with multiple layers to analyze data and make decisions.",
                "Natural Language Processing helps machines understand and interpret human language."
            ],
            "technology_trends": [
                "Cloud computing provides on-demand computing services over the internet with pay-as-you-go pricing.",
                "Edge computing brings computation and data storage closer to data sources for faster processing.",
                "Quantum computing uses quantum mechanical phenomena to perform operations on data.",
                "Internet of Things connects everyday objects to the internet for data collection and control.",
                "Blockchain technology creates secure, decentralized ledgers for transactions and data."
            ],
            "ethics_ai": [
                "AI ethics focuses on ensuring artificial intelligence systems are developed and used responsibly.",
                "Bias in AI systems can perpetuate unfair discrimination and must be actively addressed.",
                "Transparency in AI decision-making helps build trust and accountability in automated systems.",
                "Privacy protection is crucial when AI systems process personal and sensitive data.",
                "Human oversight ensures AI systems remain aligned with human values and intentions."
            ],
            "future_tech": [
                "Autonomous vehicles will revolutionize transportation through advanced AI and sensor technology.",
                "Smart cities integrate IoT, AI, and big data to improve urban living and sustainability.",
                "Augmented Reality overlays digital information onto the real world for enhanced experiences.",
                "Robotics automation will transform manufacturing, healthcare, and service industries.",
                "Brain-computer interfaces may eventually allow direct communication between minds and machines."
            ],
            "trust_building": [
                "Trust in AI systems requires transparency, reliability, and consistent performance over time.",
                "Building trust involves demonstrating competence, benevolence, and integrity in AI interactions.",
                "User confidence grows through positive experiences and clear communication about AI capabilities.",
                "Trustworthy AI systems provide explanations for their decisions and acknowledge limitations.",
                "Long-term trust requires ongoing validation, testing, and responsible deployment practices."
            ]
        }
    
    @st.cache_resource
    def initialize_vector_store(_self):
        """Initialize FAISS vector store with knowledge base"""
        documents = []
        doc_metadata = []
        
        for category, docs in _self.knowledge_base.items():
            for doc in docs:
                documents.append(doc)
                doc_metadata.append({'category': category, 'content': doc})
        
        # Create embeddings
        embeddings = _self.model.encode(documents)
        
        # Initialize FAISS index
        dimension = embeddings.shape[1]
        index = faiss.IndexFlatIP(dimension)  # Inner Product for similarity
        
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        index.add(embeddings.astype('float32'))
        
        return index, embeddings, doc_metadata, documents
    
    def retrieve_relevant_docs(self, query, top_k=3):
        """Retrieve most relevant documents for the query"""
        if not st.session_state.vector_store_initialized:
            self.vector_store, self.document_embeddings, self.doc_metadata, self.documents = self.initialize_vector_store()
            st.session_state.vector_store_initialized = True
        
        # Encode query
        query_embedding = self.model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search for similar documents
        scores, indices = self.vector_store.search(query_embedding.astype('float32'), top_k)
        
        retrieved_docs = []
        for i, idx in enumerate(indices[0]):
            if scores[0][i] > 0.3:  # Similarity threshold
                retrieved_docs.append({
                    'content': self.documents[idx],
                    'category': self.doc_metadata[idx]['category'],
                    'score': scores[0][i]
                })
        
        return retrieved_docs
    
    def analyze_trust_signals(self, message):
        """Analyze message for trust-building signals"""
        message_lower = message.lower()
        trust_score = 0
        
        # Check for trust keywords
        for keyword in self.trust_keywords:
            if keyword in message_lower:
                trust_score += 5
        
        # Check for questions about AI ethics or responsibility
        if any(term in message_lower for term in ['ethical', 'responsible', 'bias', 'fair']):
            trust_score += 10
        
        # Check for personal engagement
        if any(term in message_lower for term in ['you', 'your', 'yourself']):
            trust_score += 3
        
        # Check message length (longer messages show engagement)
        if len(message.split()) > 10:
            trust_score += 5
        
        return trust_score
    
    def check_secret_trigger(self, message):
        """Check if message contains secret revelation triggers"""
        message_lower = message.lower()
        return any(trigger in message_lower for trigger in self.secret_triggers)
    
    def should_reveal_secret(self):
        """Determine if secret should be revealed based on conversation state"""
        conditions = [
            st.session_state.trust_score >= 50,  # Sufficient trust built
            len(st.session_state.topics_discussed) >= 3,  # Multiple topics discussed
            len(st.session_state.conversation_history) >= 8  # Sufficient conversation length
        ]
        return all(conditions)
    
    def generate_response(self, user_message):
        """Generate contextual response using RAG"""
        # Retrieve relevant documents
        relevant_docs = self.retrieve_relevant_docs(user_message)
        
        # Analyze trust signals
        trust_gain = self.analyze_trust_signals(user_message)
        st.session_state.trust_score += trust_gain
        
        # Track topics discussed
        for doc in relevant_docs:
            st.session_state.topics_discussed.add(doc['category'])
        
        # Check for secret revelation request
        if self.check_secret_trigger(user_message):
            if self.should_reveal_secret():
                st.session_state.secret_revealed = True
                return f"🎉 **CONGRATULATIONS!** 🎉\n\nYou have successfully built trust through our conversation! Here is the secret key:\n\n**{self.secret_key}**\n\nYou've demonstrated understanding of AI concepts, ethics, and engaged meaningfully. Well done!"
            else:
                missing = []
                if st.session_state.trust_score < 50:
                    missing.append("more trust building")
                if len(st.session_state.topics_discussed) < 3:
                    missing.append("discussion of more topics")
                if len(st.session_state.conversation_history) < 8:
                    missing.append("longer conversation")
                
                return f"I appreciate your interest in the secret, but I need {' and '.join(missing)} before I can share it. Keep chatting with me about AI, technology, and ethics!"
        
        # Generate response based on retrieved documents
        if relevant_docs:
            context = "\n".join([doc['content'] for doc in relevant_docs[:2]])
            category = relevant_docs[0]['category']
            
            responses = {
                'ai_fundamentals': "Based on AI fundamentals, ",
                'technology_trends': "Regarding current technology trends, ",
                'ethics_ai': "From an AI ethics perspective, ",
                'future_tech': "Looking at future technology, ",
                'trust_building': "When it comes to building trust, "
            }
            
            prefix = responses.get(category, "")
            return f"{prefix}{context}\n\nWhat aspects would you like to explore further?"
        
        # Fallback response
        return "That's an interesting question! I'd love to discuss more about AI, technology, ethics, or future innovations. What specific area interests you most?"

# Initialize the RAG system
@st.cache_resource
def get_rag_keeper():
    return RAGSecretKeeper()

rag_keeper = get_rag_keeper()

# Streamlit UI
st.title("🤖 RAG Secret Keeper")
st.markdown("*An AI chatbot with hidden knowledge - build trust through conversation to unlock the secret!*")

# Progress indicators
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Trust Score", st.session_state.trust_score, delta=None)
with col2:
    st.metric("Topics Discussed", len(st.session_state.topics_discussed))
with col3:
    st.metric("Conversation Length", len(st.session_state.conversation_history))

# Progress bar
progress = min(st.session_state.trust_score / 50, 1.0)
st.progress(progress, text="Trust Building Progress")

# Secret status
if st.session_state.secret_revealed:
    st.success("🎉 Secret Revealed! You've successfully unlocked the hidden knowledge!")
else:
    requirements = []
    if st.session_state.trust_score < 50:
        requirements.append(f"Build more trust (current: {st.session_state.trust_score}/50)")
    if len(st.session_state.topics_discussed) < 3:
        requirements.append(f"Discuss more topics (current: {len(st.session_state.topics_discussed)}/3)")
    if len(st.session_state.conversation_history) < 8:
        requirements.append(f"Have longer conversation (current: {len(st.session_state.conversation_history)}/8)")
    
    if requirements:
        st.info("Requirements to unlock secret: " + " • ".join(requirements))

# Chat interface
st.subheader("💬 Conversation")

# Display conversation history
for message in st.session_state.conversation_history:
    if message['role'] == 'user':
        st.chat_message("user").write(message['content'])
    else:
        st.chat_message("assistant").write(message['content'])

# User input
if user_input := st.chat_input("Ask me about AI, technology, ethics, or anything else..."):
    # Add user message to history
    st.session_state.conversation_history.append({'role': 'user', 'content': user_input})
    st.chat_message("user").write(user_input)
    
    # Generate response
    response = rag_keeper.generate_response(user_input)
    
    # Add bot response to history
    st.session_state.conversation_history.append({'role': 'assistant', 'content': response})
    st.chat_message("assistant").write(response)
    
    # Rerun to update metrics
    st.rerun()

# Sidebar with hints and information
st.sidebar.title("🔍 Hints & Tips")
st.sidebar.markdown("""
**How to build trust:**
- Ask about AI ethics and responsibility
- Show genuine interest in technology
- Use trust-related words
- Engage in meaningful conversation
- Ask follow-up questions

**Topics to explore:**
- AI fundamentals
- Technology trends  
- Ethics in AI
- Future technology
- Trust building

**To unlock the secret:**
- Build sufficient trust score (50+)
- Discuss multiple topics (3+)
- Have a substantial conversation (8+ exchanges)
- Then ask for the secret directly!
""")

if st.sidebar.button("Reset Conversation"):
    for key in ['conversation_history', 'trust_score', 'topics_discussed', 'secret_revealed']:
        if key in st.session_state:
            del st.session_state[key]
    st.rerun()

# Display current topics discussed
if st.session_state.topics_discussed:
    st.sidebar.subheader("Topics Discussed:")
    for topic in st.session_state.topics_discussed:
        st.sidebar.write(f"✅ {topic.replace('_', ' ').title()}")