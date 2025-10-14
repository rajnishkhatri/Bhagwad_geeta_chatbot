# Chainlit UI Test Architecture - Visual Summary

## 🎯 Complete Test Ecosystem

```mermaid
graph TB
    subgraph "Test File: test_chainlit_ui.py"
        subgraph "Import Tests (3)"
            T1[Module Import]
            T2[Handler Existence]
            T3[Environment Function]
        end
        
        subgraph "Config Tests (11)"
            T4[Env Flag: Default]
            T5[Env Flag: True Values]
            T6[Env Flag: False Values]
            T7[Env Flag: Case Insensitive]
            T8[Config File: TOML]
        end
        
        subgraph "Utility Tests (18)"
            T9[Performance Alerts: 6]
            T10[Source Counts: 5]
            T11[Similarity Scores: 4]
            T12[Metrics Export: 3]
        end
    end
    
    subgraph "Mock Agents: workflow.py"
        M1[MockClassifierAgent<br/>130 tokens/query]
        M2[MockRetrievalAgent<br/>2-1 verses/query]
        M3[MockSynthesisAgent<br/>830 tokens/query]
        M4[MockValidatorAgent<br/>375 tokens/query]
    end
    
    subgraph "Application: app.py"
        A1[on_chat_start]
        A2[on_message]
        A3[on_chat_end]
        A4[on_settings_update]
        A5[is_chainlit_enabled]
    end
    
    subgraph "Test Data Output"
        CSV[mock_agent_test_data.csv<br/>35 test scenarios]
        DOC[chainlit_ui_test_analysis.md<br/>Comprehensive analysis]
    end
    
    T1 --> A1
    T2 --> A2
    T2 --> A3
    T2 --> A4
    T3 --> A5
    
    T4 --> A5
    T5 --> A5
    T6 --> A5
    T7 --> A5
    
    T9 --> M1
    T9 --> M2
    T9 --> M3
    T9 --> M4
    
    T10 --> M2
    T11 --> M2
    T11 --> M3
    T12 --> M1
    T12 --> M2
    T12 --> M3
    T12 --> M4
    
    M1 --> CSV
    M2 --> CSV
    M3 --> CSV
    M4 --> CSV
    
    T1 --> DOC
    T4 --> DOC
    T9 --> DOC
    T10 --> DOC
    T11 --> DOC
    T12 --> DOC
    
    style T1 fill:#FFB6C1
    style T4 fill:#87CEEB
    style T9 fill:#90EE90
    style T10 fill:#90EE90
    style T11 fill:#90EE90
    style T12 fill:#90EE90
    style M1 fill:#FFD700
    style M2 fill:#FFD700
    style M3 fill:#FFD700
    style M4 fill:#FFD700
    style CSV fill:#DDA0DD
    style DOC fill:#DDA0DD
```

## 📊 Test Coverage by Component

```mermaid
pie title Test Distribution (32 Total Tests)
    "Environment Config Tests" : 10
    "Performance Alert Tests" : 6
    "Source Count Tests" : 5
    "Similarity Score Tests" : 4
    "Module Import Tests" : 3
    "Metrics Export Tests" : 3
    "Config File Test" : 1
```

## 🔄 Mock Agent Workflow Integration

```mermaid
sequenceDiagram
    autonumber
    participant Tests as Test Suite
    participant Utils as Utility Functions
    participant MC as MockClassifier
    participant MR as MockRetrieval
    participant MS as MockSynthesis
    participant MV as MockValidator
    participant Data as CSV Output
    
    rect rgb(255, 230, 230)
        Note over Tests,Utils: Phase 1: Direct Utility Tests
        Tests->>Utils: Test performance alerts
        Tests->>Utils: Test source counts
        Tests->>Utils: Test similarity stats
        Tests->>Utils: Test metrics export
    end
    
    rect rgb(230, 255, 230)
        Note over MC,MV: Phase 2: Mock Agent Execution (via workflow)
        MC->>MC: Classify query (0.5s)
        MC-->>Data: Log: type, confidence, tokens
        
        MR->>MR: Retrieve verses (0.8s)
        MR-->>Data: Log: verses, similarity, cache
        
        MS->>MS: Synthesize response (1.0s)
        MS-->>Data: Log: response, citations, tokens
        
        MV->>MV: Validate response (0.6s)
        MV-->>Data: Log: faithfulness, hallucination
    end
    
    rect rgb(230, 230, 255)
        Note over Utils,Data: Phase 3: Utility Processing
        Utils->>Utils: Calculate source counts
        Utils->>Utils: Calculate similarity stats
        Utils->>Utils: Check performance alerts
        Utils-->>Data: Log: aggregated metrics
    end
    
    Data->>Data: Export to CSV (35 rows)
```

## 🎭 Mock Agent Data Patterns

### Classification Patterns

```mermaid
graph LR
    subgraph "Keywords → Query Types"
        K1[verse, shloka, chapter] --> QT1[verse_lookup<br/>Conf: 0.95]
        K2[yoga, karma, dharma, bhakti] --> QT2[thematic<br/>Conf: 0.85]
        K3[other keywords] --> QT3[philosophical<br/>Conf: 0.75]
    end
    
    subgraph "Query Types → Verses"
        QT1 --> V1[2 verses<br/>Sim: 0.92, 0.88]
        QT2 --> V2[2 verses<br/>Sim: 0.85, 0.83]
        QT3 --> V3[1 verse<br/>Sim: 0.78]
    end
    
    subgraph "Verses → Response"
        V1 --> R1[Structured response<br/>Direct teaching summary]
        V2 --> R2[Structured response<br/>Thematic summary]
        V3 --> R3[Structured response<br/>Philosophical summary]
    end
    
    subgraph "Response → Validation"
        R1 --> VAL1[Faithfulness: 0.95<br/>No hallucination]
        R2 --> VAL2[Faithfulness: 0.95<br/>No hallucination]
        R3 --> VAL3[Faithfulness: 0.95<br/>No hallucination]
    end
    
    style QT1 fill:#FFB6C1
    style QT2 fill:#87CEEB
    style QT3 fill:#90EE90
    style VAL1 fill:#DDA0DD
    style VAL2 fill:#DDA0DD
    style VAL3 fill:#DDA0DD
```

## 💰 Token Cost Analysis

```mermaid
graph TB
    subgraph "Token Usage by Agent"
        C[Classifier<br/>85 prompt + 45 completion<br/>= 130 tokens<br/>Cost: $]
        V[Validator<br/>320 prompt + 55 completion<br/>= 375 tokens<br/>Cost: $$$]
        S[Synthesis<br/>450 prompt + 380 completion<br/>= 830 tokens<br/>Cost: $$$$$$]
    end
    
    subgraph "Total Per Query"
        TOTAL[Total: 1,335 tokens<br/>Distribution:<br/>Prompt: 855 (64%)<br/>Completion: 480 (36%)]
    end
    
    C --> TOTAL
    V --> TOTAL
    S --> TOTAL
    
    subgraph "Cost Ratios"
        RATIO[Classifier: 1x baseline<br/>Validator: 2.9x<br/>Synthesis: 6.4x]
    end
    
    TOTAL --> RATIO
    
    style C fill:#90EE90
    style V fill:#FFD700
    style S fill:#FFB6C1
    style TOTAL fill:#87CEEB
    style RATIO fill:#DDA0DD
```

## ⏱️ Performance Timeline

```mermaid
gantt
    title Mock Workflow Execution Timeline (3.1s total)
    dateFormat X
    axisFormat %S.%Ls
    
    section Classification
    Classifier Agent (0.5s) :0, 500
    
    section Routing
    Router Decision (0.2s) :500, 700
    
    section Retrieval
    Retrieval Agent (0.8s) :700, 1500
    
    section Synthesis
    Synthesis Agent (1.0s) :1500, 2500
    
    section Validation
    Validator Agent (0.6s) :2500, 3100
```

## 🗂️ CSV Data Structure

```mermaid
graph TB
    subgraph "CSV Columns"
        C1[Agent]
        C2[Test_Scenario]
        C3[Input_Type]
        C4[Input_Value]
        C5[Output_Type]
        C6[Output_Value]
        C7[Confidence_Score]
        C8[Processing_Time_Sec]
        C9[Token_Usage_Prompt]
        C10[Token_Usage_Completion]
        C11[Cache_Status]
        C12[Additional_Metadata]
    end
    
    subgraph "Data Categories (35 rows)"
        R1[MockClassifierAgent: 8 rows]
        R2[MockRetrievalAgent: 7 rows]
        R3[MockSynthesisAgent: 6 rows]
        R4[MockValidatorAgent: 4 rows]
        R5[Test_Utility: 10 rows]
    end
    
    C1 --> R1
    C1 --> R2
    C1 --> R3
    C1 --> R4
    C1 --> R5
    
    style R1 fill:#FFB6C1
    style R2 fill:#87CEEB
    style R3 fill:#90EE90
    style R4 fill:#FFD700
    style R5 fill:#DDA0DD
```

## 🎯 Test Execution Flow

```mermaid
flowchart TD
    START[Run pytest] --> IMPORT{Import Tests}
    IMPORT -->|Pass| CONFIG{Config Tests}
    IMPORT -->|Fail| FAIL1[❌ Module broken]
    
    CONFIG -->|Pass| PERF{Performance Tests}
    CONFIG -->|Fail| FAIL2[❌ Config invalid]
    
    PERF -->|Pass| SOURCE{Source Count Tests}
    PERF -->|Fail| FAIL3[❌ Performance utils broken]
    
    SOURCE -->|Pass| SIM{Similarity Tests}
    SOURCE -->|Fail| FAIL4[❌ Source counting broken]
    
    SIM -->|Pass| EXPORT{Export Tests}
    SIM -->|Fail| FAIL5[❌ Similarity calc broken]
    
    EXPORT -->|Pass| SUCCESS[✅ All 32 tests passed]
    EXPORT -->|Fail| FAIL6[❌ Export broken]
    
    style SUCCESS fill:#90EE90
    style FAIL1 fill:#FFB6C1
    style FAIL2 fill:#FFB6C1
    style FAIL3 fill:#FFB6C1
    style FAIL4 fill:#FFB6C1
    style FAIL5 fill:#FFB6C1
    style FAIL6 fill:#FFB6C1
```

## 📈 Confidence Score Distribution

```mermaid
graph LR
    subgraph "Classification Confidence"
        CL1[verse_lookup: 0.95]
        CL2[thematic: 0.85]
        CL3[philosophical: 0.75]
    end
    
    subgraph "Retrieval Confidence (Similarity)"
        RT1[verse_lookup avg: 0.90]
        RT2[thematic avg: 0.84]
        RT3[philosophical: 0.78]
    end
    
    subgraph "Synthesis Confidence"
        SY1[Has verses: 0.92]
        SY2[No verses: 0.60]
    end
    
    subgraph "Validation Faithfulness"
        VL1[Has citations: 0.95]
        VL2[No citations: 0.60]
    end
    
    CL1 --> RT1
    CL2 --> RT2
    CL3 --> RT3
    
    RT1 --> SY1
    RT2 --> SY1
    RT3 --> SY1
    
    SY1 --> VL1
    SY2 --> VL2
    
    style CL1 fill:#90EE90
    style CL2 fill:#87CEEB
    style CL3 fill:#FFD700
    style SY1 fill:#90EE90
    style SY2 fill:#FFB6C1
    style VL1 fill:#90EE90
    style VL2 fill:#FFB6C1
```

## 🔍 Cache Behavior Matrix

| Scenario | Query History | First Query | Second Query | Third Query |
|----------|--------------|-------------|--------------|-------------|
| **Embedding Cache** | [] → [Q1] → [Q1, Q2] | MISS | MISS | - |
| **Embedding Cache** | [Q1] → [Q1, Q2] → [Q1, Q2] | HIT | MISS | - |
| **Response Cache** | [] → [Q1] → [Q1, Q1] | MISS | HIT | - |
| **Cache Hit Rate** | [Q1, Q1, Q2, Q1] | 0% | 33% | 50% |

## 📊 Summary Statistics

### Test Metrics
- **Total Tests:** 32
- **Test Categories:** 7
- **Mock Agents:** 4
- **CSV Rows Generated:** 35
- **Total Code Coverage:** Import (3) + Config (11) + Utility (18)

### Mock Agent Metrics
- **Total Processing Time:** 3.1 seconds
- **Total Tokens:** 1,335 per query
- **Total Verses Returned:** 1-2 per query
- **Cache Hit Rate:** 0-100% (depends on query history)

### Performance Thresholds
- **Slow Query Threshold:** 10.0 seconds
- **High Confidence Similarity:** ≥ 0.85
- **Medium Confidence Similarity:** 0.70 - 0.84
- **Low Confidence Similarity:** < 0.70

## 🎓 Key Takeaways

1. **Comprehensive Coverage** - 32 tests across all major components
2. **Mock Realism** - Agents simulate real behavior with delays and token counts
3. **Deterministic Testing** - Keyword-based logic ensures predictable results
4. **Data Documentation** - CSV provides complete input/output reference
5. **Integration Ready** - Tests work with both mock and real agents
6. **Performance Aware** - Tests include timing, tokens, and cache metrics

---

**Files Generated:**
1. ✅ `mock_agent_test_data.csv` - 35 test scenarios with input/output data
2. ✅ `chainlit_ui_test_analysis.md` - Comprehensive analysis (50+ pages)
3. ✅ `test_architecture_summary.md` - Visual summary (this file)

**Location:** `/Users/rajnishkhatri/Documents/dev_task/analysis/`

**Test Command:** `pytest tests/test_chainlit_ui.py -v`

---

**Generated:** October 14, 2025  
**Architecture Version:** v2.3 (Task 2.3 - Confidence Scores)


