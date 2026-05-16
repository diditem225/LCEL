# Multiturn Reasoning Chatbot using LCEL

## Overview
This project demonstrates LangChain Expression Language (LCEL) by building a reasoning chatbot that decomposes complex questions into sub-questions, answers them in parallel, and synthesizes a final response.

## LCEL Pipes Usage
LCEL pipes (`|`) are used throughout to compose Runnables:
1. **Decomposer**: `decompose_prompt | ChatGroq` - chains prompt template with Groq LLM
2. **Answer Chain**: `answer_prompt | ChatGroq` - creates reusable sub-question answerer
3. **Combiner**: `format_runnable | combine_prompt | ChatGroq` - three-stage synthesis
4. **Full Pipeline**: `decomposer | parse_subq_runnable | run_answers_runnable | combiner` - complete flow

## Why Batch Helps
The `batch()` method in `run_answers()` processes all sub-questions simultaneously rather than sequentially. For 3 sub-questions taking 2 seconds each, batch reduces total time from 6 seconds (sequential) to ~2 seconds (parallel), significantly improving efficiency for multi-part reasoning tasks.

## Files
- `lcel_reasoning_chatbot.py` - Main CLI implementation
- `app.py` - Flask web application with streaming
- `templates/index.html` - Web interface
- `test_lcel_chatbot.py` - Unit tests
- `README.md` - This documentation
- `requirements.txt` - Python dependencies
- `.env.example` - Environment configuration template

## Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Create .env file from example
cp .env.example .env

# Add your Groq API key to .env
# Get your key from: https://console.groq.com/
# GROQ_API_KEY=your_key_here
```

## Running

### CLI Version
```bash
python lcel_reasoning_chatbot.py
```

### Web App Version (Recommended)
```bash
python app.py
```
Then open your browser to: `http://localhost:5000`

**Features:**
- 🎯 Real-time streaming responses
- 📊 Multiple sub-questions answered simultaneously in different divs
- 🎨 Beautiful, responsive UI
- ⚡ Live typing effect as answers generate
- 📝 Final synthesis after all sub-questions complete

## Testing
```bash
python test_lcel_chatbot.py
```

## Architecture

### 1. Decomposer Stage
- **Input**: Complex question
- **Process**: Groq LLM (llama-3.3-70b-versatile) breaks it into ≤3 numbered sub-questions
- **Output**: List of sub-questions
- **LCEL**: `PromptTemplate | ChatGroq | RunnableLambda(parser)`

### 2. Answer Stage
- **Input**: List of sub-questions
- **Process**: Batch processing of all sub-questions (parallel)
- **Output**: Structured answers with reasoning steps
- **LCEL**: Uses `batch()` for parallel execution

### 3. Synthesis Stage
- **Input**: All sub-answers
- **Process**: Combines into final answer with confidence
- **Output**: Three-line summary (answer, key points, confidence)
- **LCEL**: `RunnableLambda(formatter) | PromptTemplate | ChatGroq`

## Example Output

### Question 1: "How can I reduce latency in a web app that serves ML predictions?"

**Decomposed Sub-questions:**
1. What are the main causes of latency in ML prediction serving?
2. What caching strategies can reduce prediction latency?
3. How can model optimization techniques improve response time?

**Sub-answers:**
1. Answer: Latency stems from model inference time, network overhead, and data preprocessing
   Steps:
   - Large model size increases computation time
   - Network round-trips add delays
   - Data transformation before prediction takes time

2. Answer: Implement Redis caching for frequent predictions and result memoization
   Steps:
   - Cache predictions for identical inputs
   - Use TTL-based expiration for freshness
   - Implement cache warming for common queries

3. Answer: Use model quantization, pruning, and batch inference
   Steps:
   - Quantize model weights to reduce size
   - Prune unnecessary parameters
   - Batch multiple predictions together

**Final Synthesis:**
Final Answer: Reduce latency through caching, model optimization, and efficient infrastructure
Key points: - Cache frequent predictions; - Optimize model size and inference; - Use batch processing
Confidence: high

---

### Question 2: "What are the best practices for securing a REST API?"

**Decomposed Sub-questions:**
1. What authentication mechanisms should be used for REST APIs?
2. How can you prevent common API vulnerabilities?
3. What rate limiting and monitoring practices are essential?

**Sub-answers:**
1. Answer: Use OAuth 2.0 or JWT tokens for stateless authentication
   Steps:
   - Implement token-based authentication
   - Use HTTPS for all communications
   - Rotate secrets regularly

2. Answer: Validate all inputs, use parameterized queries, and implement CORS properly
   Steps:
   - Sanitize and validate user inputs
   - Prevent SQL injection with prepared statements
   - Configure CORS to allow only trusted origins

3. Answer: Implement rate limiting per user/IP and log all API access
   Steps:
   - Set request limits per time window
   - Monitor for unusual patterns
   - Log authentication attempts and errors

**Final Synthesis:**
Final Answer: Secure REST APIs with token authentication, input validation, and rate limiting
Key points: - Use OAuth/JWT authentication; - Validate inputs and prevent injection; - Monitor and rate limit requests
Confidence: high

## Key Learning Points

1. **LCEL Composition**: Chains are built declaratively using `|` operator
2. **Parallel Processing**: `batch()` enables efficient multi-query execution
3. **Plain Text Parsing**: Regex-based parsing is simple and debuggable
4. **Runnable Lambda**: Wraps Python functions into LCEL-compatible components
5. **Modular Design**: Each stage is independently testable and reusable

## Assignment Deliverables

When running this project, submit:
1. The decomposed sub-questions (as a copied numbered list)
2. The sub-answers (plain text blocks showing Answer + Steps)
3. The final 3-line synthesis from the combiner
4. This README explaining where LCEL pipes were used and why batch helps

## Optional Enhancements
- Add streaming support for real-time output
- Implement JSON mode for structured parsing
- Add conversation memory for multi-turn dialogue
- Create web interface with Flask/FastAPI
- Add more sophisticated error handling
