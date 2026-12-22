# Web Interface Langraph Version
This version utilises langraph 

## Changes
Only the agent file and prompt file is changed
## Flow Diagram
```mermaid
sequenceDiagram
    actor User
    participant UI as templates/index.html
    participant App as app.py
    participant Routes as routes.py
    participant Agent as agent.py (LangGraph)
    participant Prompts as prompts.py
    participant LLM as Gemini API

    Note over App,Routes: Startup (happens once)
    App->>Routes: register_routes(app)

    Note over User,UI: Request starts
    User->>UI: Enters job role & clicks Generate
    UI->>Routes: POST /api/analyze-role { "role": "..." }
    Routes->>Routes: Validate role is not empty
    Routes->>Agent: analyze_job_role(role)

    Note over Agent,LLM: Step 1: Sequential Node
    Agent->>Prompts: layman_messages(role)
    Prompts-->>Agent: [SystemMessage, HumanMessage]
    Agent->>LLM: invoke(layman_messages)
    LLM-->>Agent: AIMessage (layman explanation)
    Agent->>Agent: _extract_text(resp.content) -> saves to RoleState

    Note over Agent,LLM: Step 2: Parallel Fan-Out Nodes
    par target_companies_node
        Agent->>Prompts: target_messages(role, layman_summary)
        Prompts-->>Agent: messages + TargetList schema
        Agent->>LLM: structured_invoke()
        LLM-->>Agent: TargetList
    and naukri_search_node
        Agent->>Prompts: naukri_messages(role, layman_summary)
        Prompts-->>Agent: messages + NaukriQueries schema
        Agent->>LLM: structured_invoke()
        LLM-->>Agent: NaukriQueries
    and pitch_node
        Agent->>Prompts: pitch_messages(role, layman_summary)
        Prompts-->>Agent: messages
        Agent->>LLM: invoke()
        LLM-->>Agent: AIMessage -> _extract_text()
    end

    Agent-->>Routes: Returns final RoleState dict
    Routes-->>UI: HTTP 200 JSON response
    UI->>User: Renders Role Summary, Pitch, Targets & Naukri Queries
```