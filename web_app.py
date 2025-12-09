# Web Chat Application with Azure AI Agent
# pip install flask azure-ai-projects azure-identity

from flask import Flask, render_template, request, jsonify
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient

app = Flask(__name__)

# Azure AI configuration
myEndpoint = "https://sirasitb-2130-resource.services.ai.azure.com/api/projects/sirasitb-2130"
myAgent = "expense-agent"

# Initialize clients
project_client = AIProjectClient(
    endpoint=myEndpoint,
    credential=DefaultAzureCredential(),
)
agent = project_client.agents.get(agent_name=myAgent)
openai_client = project_client.get_openai_client()

print(f"Retrieved agent: {agent.name}")


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "")
    
    if not user_message:
        return jsonify({"error": "No message provided"}), 400
    
    try:
        response = openai_client.responses.create(
            input=[{"role": "user", "content": user_message}],
            extra_body={"agent": {"name": agent.name, "type": "agent_reference"}},
        )
        return jsonify({"response": response.output_text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)
