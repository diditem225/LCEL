from flask import Flask, render_template, request, jsonify, Response
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableLambda
from langchain_groq import ChatGroq
import re
import json
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

decompose_prompt = PromptTemplate.from_template(
    "Split the question into up to 3 concise sub-questions. "
    "Return them as a numbered list (1., 2., 3.), nothing else.\n\n"
    "Question:\n{question}"
)

decomposer = decompose_prompt | ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)


def parse_numbered_subquestions(base_msg):
    text = getattr(base_msg, "content", str(base_msg)).strip()
    lines = re.split(r"\r?\n", text)
    subqs = []
    for line in lines:
        m = re.match(r"\s*\d+\s*[.)]\s*(.*\S.*)$", line)
        if m:
            subqs.append(m.group(1).strip())
    if not subqs and text:
        subqs = [text]
    return subqs


answer_prompt = PromptTemplate.from_template(
    "You are a concise assistant. For the sub-question below, produce:\n"
    "Answer: <one-line answer>\nSteps:\n- <step1>\n- <step2>\n"
    "Keep it short.\n\n"
    "Sub-question: {subq}"
)


def stream_answer(subq, subq_index):
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.2)
    chain = answer_prompt | llm
    
    for chunk in chain.stream({"subq": subq}):
        content = getattr(chunk, "content", str(chunk))
        if content:
            yield json.dumps({
                "index": subq_index,
                "content": content,
                "done": False
            }) + "\n"
    
    yield json.dumps({
        "index": subq_index,
        "content": "",
        "done": True
    }) + "\n"


combine_prompt = PromptTemplate.from_template(
    "Synthesize a single concise final answer from these numbered sub-answer blocks.\n\n"
    "Input (each item is like 'Answer: ...' and 'Steps: - ...'):\n{subanswers_text}\n\n"
    "Return exactly three lines:\n"
    "1) Final Answer: <one line>\n"
    "2) Key points: - <p1>; - <p2>\n"
    "3) Confidence: <low/medium/high>"
)


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/decompose', methods=['POST'])
def decompose():
    data = request.json
    question = data.get('question', '')
    
    if not question:
        return jsonify({"error": "No question provided"}), 400
    
    try:
        result = decomposer.invoke({"question": question})
        subquestions = parse_numbered_subquestions(result)
        return jsonify({"subquestions": subquestions})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/stream_answers', methods=['POST'])
def stream_answers():
    data = request.json
    subquestions = data.get('subquestions', [])
    
    if not subquestions:
        return jsonify({"error": "No sub-questions provided"}), 400
    
    def generate():
        import threading
        import queue
        
        output_queue = queue.Queue()
        
        def stream_subquestion(subq, idx):
            try:
                for chunk in stream_answer(subq, idx):
                    output_queue.put(chunk)
            except Exception as e:
                output_queue.put(json.dumps({
                    "index": idx,
                    "content": f"Error: {str(e)}",
                    "done": True
                }) + "\n")
        
        threads = []
        for idx, subq in enumerate(subquestions):
            thread = threading.Thread(target=stream_subquestion, args=(subq, idx))
            thread.start()
            threads.append(thread)
        
        completed = [False] * len(subquestions)
        
        while not all(completed):
            try:
                chunk = output_queue.get(timeout=0.1)
                yield f"data: {chunk}\n\n"
                
                try:
                    data = json.loads(chunk)
                    if data.get("done"):
                        completed[data["index"]] = True
                except:
                    pass
            except queue.Empty:
                continue
        
        for thread in threads:
            thread.join()
        
        yield f"data: {json.dumps({'all_done': True})}\n\n"
    
    return Response(generate(), mimetype='text/event-stream')


@app.route('/synthesize', methods=['POST'])
def synthesize():
    data = request.json
    subanswers = data.get('subanswers', [])
    
    if not subanswers:
        return jsonify({"error": "No sub-answers provided"}), 400
    
    try:
        blocks = []
        for i, answer in enumerate(subanswers, start=1):
            blocks.append(f"{i}. {answer}")
        
        subanswers_text = "\n".join(blocks)
        
        llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.0)
        chain = combine_prompt | llm
        result = chain.invoke({"subanswers_text": subanswers_text})
        
        final_answer = getattr(result, "content", str(result))
        return jsonify({"final_answer": final_answer})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000, threaded=True)
