# E-Commerce Product Recommender

This project introduces hybrid querying using both vectors and metadata filters. You will build a retail chatbot that understands semantic queries while strictly respecting filters like price ranges or brand names.

Consume the e-commerce catalog of products, ingesting the product descriptions but keeping price, category, and in_stock as metadata.

Create the chat experience using the dropdown list UI controls for budget and category, along with a text-based query for natural language input.

For a user querying "durable hiking boots for winter", perform the vector similarity search but use a stringent metadata filter from Pinecone such as price < 150 AND category == 'shoes'.

Feed the filtered products to the LLM to generate a nice response.


```mermaid
flowchart TD
    A["Browser UI (index.html)<br/>Query + Category + Budget + Brand + In-Stock"] -->|POST /api/recommend| B["Flask Route (app.py)"]
    B --> C{"Pydantic Validation<br/>(schemas.py)"}
    C -->|Invalid| D["400 Bad Request<br/>Show validation hint"]
    C -->|Valid| E["Compile Metadata Filter<br/>(retriever.py)"]

    E --> F{"Any active filters<br/>or stock toggle?"}
    F -->|Yes| G["Build Pinecone Filter<br/>$and, $eq, $lt, in_stock"]
    F -->|No| H["filter = None<br/>(omit arg)"]

    G --> I["Embed Query Text<br/>(matching ingest model)"]
    H --> I

    I --> J["Pinecone Index.query()<br/>vector, top_k, include_metadata=True, filter"]
    J --> K{"Matches found?"}

    K -->|No| L["Deterministic Fallback<br/>Zero-match message + Broaden Filters"]
    K -->|Yes| M["Grounded LLM Synthesis<br/>(recommender.py)"]

    M --> N{"LLM call OK?"}
    N -->|No| O["Card-Only Fallback<br/>Return raw Pinecone matches"]
    N -->|Yes| P["Assemble JSON Response<br/>reply + products + applied_filter"]

    L --> Q["Render UI<br/>Chips + cards/suggestions"]
    O --> Q
    P --> Q

```