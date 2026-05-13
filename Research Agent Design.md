# **Multi-Agent Autonomous Research Generation System**

## **Full System Design Document**

---

# **1\. Overview**

The Multi-Agent Autonomous Research Generation System is a literature-driven AI platform designed to autonomously analyze newly published scientific research, generate novel hypotheses, critique and refine proposed ideas, and synthesize reproducible experimental code repositories for human review and publication.

The system combines:

* retrieval-augmented reasoning,  
* multi-agent orchestration,  
* persistent research memory,  
* structured self-critique,  
* and automated repository generation

into a unified research workflow.

Unlike conventional RAG assistants or summarization systems, the platform focuses on:

1. identifying unexplored research gaps,  
2. synthesizing cross-paper insights,  
3. proposing novel research directions,  
4. and generating implementation-ready research scaffolds.

The platform is intentionally designed with a deterministic orchestration architecture and explicit human approval stages to maximize controllability, traceability, and reliability.

---

# **2\. System Objectives**

The system is designed to:

* Continuously ingest newly published scientific literature  
* Perform semantic retrieval across research corpora  
* Generate structured literature syntheses  
* Identify underexplored research opportunities  
* Produce novel research hypotheses  
* Critically evaluate generated ideas  
* Generate reproducible experiment repositories  
* Maintain persistent long-term research memory  
* Support iterative human-guided research exploration  
* Automate GitHub repository generation and publication

---

# **3\. High-Level Architecture**

                   ┌─────────────────────┐  
                    │   User Research     │  
                    │      Topic          │  
                    └──────────┬──────────┘  
                               │  
                               ▼  
                    ┌─────────────────────┐  
                    │    Planner Agent    │  
                    └──────────┬──────────┘  
                               │  
                               ▼  
                    ┌─────────────────────┐  
                    │   Research Agent    │  
                    │  (RAG \+ Synthesis)  │  
                    └──────────┬──────────┘  
                               │  
                               ▼  
                    ┌─────────────────────┐  
                    │ Hypothesis Agent    │  
                    └──────────┬──────────┘  
                               │  
                               ▼  
                    ┌─────────────────────┐  
                    │    Critic Agent     │  
                    └──────────┬──────────┘  
                               │  
                               ▼  
                    ┌─────────────────────┐  
                    │ Human Approval Gate │  
                    └──────────┬──────────┘  
                               │  
                 approve       │  
              ┌────────────────┘  
              ▼  
    ┌────────────────────────────┐  
    │    Engineering Agent       │  
    │  (Repository Generation)   │  
    └────────────┬───────────────┘  
                 │  
                 ▼  
    ┌────────────────────────────┐  
    │     Repo Builder Agent     │  
    └────────────┬───────────────┘  
                 │  
                 ▼  
    ┌────────────────────────────┐  
    │   GitHub Publication       │  
    └────────────────────────────┘

---

# **4\. System Design Philosophy**

The platform follows several core architectural principles.

## **4.1 Deterministic Orchestration**

The system does not rely on emergent autonomous behavior between agents.

Instead:

* agents operate as deterministic state transformations,  
* orchestration is explicit,  
* transitions are predefined,  
* and all outputs are stored in a centralized shared state.

This improves:

* debuggability,  
* reliability,  
* reproducibility,  
* and observability.

---

## **4.2 Stateless Agent Design**

Agents do not maintain hidden internal memory.

Each agent:

* receives the current global system state,  
* performs a specialized transformation,  
* and returns an updated state object.

All persistent information is stored externally.

---

## **4.3 Human-Guided Autonomy**

The platform is intentionally designed with a mandatory human approval stage before repository generation and publication.

This prevents:

* uncontrolled code generation,  
* low-quality hypothesis publication,  
* and unsupported research claims.

---

# **5\. Multi-Agent Architecture**

---

# **5.1 Planner Agent**

## **Responsibilities**

The Planner Agent:

* decomposes high-level research topics,  
* identifies relevant subdomains,  
* generates retrieval queries,  
* and defines downstream research objectives.

## **Inputs**

* user research topic  
* optional domain constraints

## **Outputs**

* structured research plan  
* retrieval objectives  
* search query list

## **Example Output**

{  
  "subtopics": \[  
    "test-time reasoning",  
    "multi-agent coordination",  
    "self-critique methods"  
  \],  
  "search\_queries": \[  
    "...",  
    "..."  
  \]  
}

---

# **5.2 Research Agent**

## **Responsibilities**

The Research Agent:

* retrieves relevant literature,  
* performs semantic clustering,  
* synthesizes findings,  
* identifies limitations,  
* and constructs a structured research representation.

## **Retrieval Sources**

The system retrieves literature from:

* arXiv  
* Semantic Scholar  
* technical blogs  
* benchmark repositories  
* conference proceedings

## **Internal Components**

### **Retrieval Layer**

* embedding generation  
* vector similarity search  
* citation-aware ranking

### **Synthesis Layer**

* cluster summarization  
* cross-paper comparison  
* limitation extraction  
* contradiction identification

## **Outputs**

{  
  "papers": \[...\],  
  "clusters": \[...\],  
  "limitations": \[...\],  
  "open\_questions": \[...\]  
}

---

# **5.3 Hypothesis Agent**

## **Responsibilities**

The Hypothesis Agent:

* synthesizes new research directions,  
* combines insights across papers,  
* identifies unexplored intersections,  
* and formulates testable hypotheses.

## **Goals**

Generated hypotheses should be:

* novel,  
* feasible,  
* grounded in retrieved literature,  
* and implementation-oriented.

## **Example Outputs**

{  
  "hypotheses": \[  
    {  
      "title": "...",  
      "description": "...",  
      "supporting\_papers": \[...\],  
      "proposed\_experiment": "..."  
    }  
  \]  
}

---

# **5.4 Critic Agent**

## **Responsibilities**

The Critic Agent performs structured self-evaluation.

It evaluates:

* novelty,  
* feasibility,  
* implementation complexity,  
* evidentiary support,  
* logical consistency,  
* and overlap with existing work.

## **Purpose**

The Critic Agent functions as:

* a verification layer,  
* a hallucination reduction mechanism,  
* and a quality control system.

## **Example Output**

{  
  "score": 7.9,  
  "novelty": 8.5,  
  "feasibility": 6.8,  
  "concerns": \[  
    "...",  
    "..."  
  \],  
  "recommendation": "revise"  
}

---

# **5.5 Human Approval Stage**

## **Responsibilities**

Before repository generation:

* all generated hypotheses,  
* supporting evidence,  
* literature synthesis,  
* and implementation plans

are presented for explicit human review.

## **Human Decisions**

The user may:

* approve,  
* reject,  
* or request revision.

## **Importance**

This stage acts as:

* the primary safety mechanism,  
* the quality assurance checkpoint,  
* and the final research direction validator.

---

# **5.6 Engineering Agent**

## **Responsibilities**

The Engineering Agent converts approved hypotheses into structured research repositories.

## **Generated Artifacts**

The agent may generate:

* training pipelines,  
* evaluation scaffolds,  
* configuration files,  
* dataset loaders,  
* experiment templates,  
* and documentation.

## **Constraints**

The Engineering Agent focuses on:

* repository completeness,  
* structural coherence,  
* and reproducibility scaffolding.

The system does not autonomously execute experiments.

---

# **5.7 Repository Builder Agent**

## **Responsibilities**

The Repository Builder:

* organizes generated files,  
* constructs repository structure,  
* generates README files,  
* and prepares publication metadata.

## **Example Repository Structure**

/project  
    /src  
    /configs  
    /experiments  
    /data  
    README.md  
    requirements.txt

---

# **5.8 GitHub Publication Layer**

## **Responsibilities**

The publication layer:

* creates repositories,  
* commits generated artifacts,  
* pushes code,  
* and attaches generated documentation.

## **Metadata Included**

Generated repositories include:

* literature summary,  
* hypothesis description,  
* implementation overview,  
* and citation references.

---

# **6\. Orchestration System**

---

# **6.1 Shared Global State**

The platform uses a centralized shared state object.

class ResearchState(TypedDict):  
    topic: str

    papers: list  
    synthesis: dict

    hypotheses: list  
    critiques: list

    decision: str | None

    repo\_spec: dict | None  
    repo\_files: dict | None

    history: list

---

# **6.2 Agent Execution Model**

Each agent is implemented as:

def agent(state: ResearchState) \-\> ResearchState:  
    ...

Agents:

* consume state,  
* modify relevant fields,  
* and append outputs to execution history.

---

# **6.3 State Transition Graph**

planner  
   ↓  
research  
   ↓  
hypothesis  
   ↓  
critic  
   ↓  
human\_gate  
   ↓  
engineering  
   ↓  
repo\_builder  
   ↓  
publisher

---

# **6.4 Revision Loop**

If:

* critic score is low,  
* or user requests revision,

the system loops back to:

* hypothesis generation,  
* or research expansion.

---

# **7\. Retrieval and Memory System**

---

# **7.1 Vector Database**

The system uses semantic retrieval to support:

* paper similarity search,  
* topic clustering,  
* and long-term memory.

## **Candidate Databases**

* ChromaDB  
* pgvector

---

# **7.2 Embeddings**

Scientific literature embeddings are generated using:

* sentence-transformers  
* scientific embedding models

---

# **7.3 Persistent Research Memory**

The system stores:

* prior hypotheses,  
* explored research directions,  
* generated repositories,  
* citation relationships,  
* and historical critiques.

This enables:

* longitudinal research exploration,  
* redundancy avoidance,  
* and iterative refinement.

---

# **8\. Technology Stack**

---

# **8.1 Language Models**

Primary model:

* Meta Llama 3.x (locally hosted)

Potential extensions:

* model ensembles  
* specialist reasoning models

---

# **8.2 Backend**

Core backend stack:

* Python  
* FastAPI  
* asyncio-based task management

---

# **8.3 Retrieval Infrastructure**

* ChromaDB or pgvector  
* sentence-transformers  
* semantic clustering pipelines

---

# **8.4 APIs**

External integrations:

* arXiv API  
* Semantic Scholar API  
* GitHub API

---

# **9\. Reliability and Safety**

---

# **9.1 Hallucination Reduction**

The system reduces hallucinations through:

* retrieval grounding,  
* structured citations,  
* critic evaluation,  
* and human review.

---

# **9.2 Structured Outputs**

All agents generate:

* schema-constrained outputs,  
* explicit reasoning fields,  
* and traceable citations.

---

# **9.3 Deterministic Orchestration**

The orchestration layer is:

* explicit,  
* inspectable,  
* and reproducible.

This avoids uncontrolled emergent agent interactions.

---

# **10\. Scalability Extensions**

Potential future extensions include:

* multi-modal paper understanding  
* benchmark-aware experiment generation  
* automated ablation proposal generation  
* citation graph reasoning  
* collaborative multi-user research sessions  
* long-horizon research planning  
* branching hypothesis exploration trees  
* multi-agent voting systems  
* automated literature monitoring pipelines

---

# **11\. Novelty and Differentiation**

The platform differs from conventional RAG systems by combining:

* autonomous literature synthesis,  
* structured hypothesis generation,  
* reflective self-critique,  
* persistent research memory,  
* deterministic multi-agent orchestration,  
* and automated repository generation.

The system focuses on active research ideation and implementation planning rather than passive summarization or conversational assistance.

