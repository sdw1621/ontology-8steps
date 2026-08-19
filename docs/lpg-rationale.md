# LPG(Labeled Property Graph)를 택한 근거

> **문서 목적** — 본 프로젝트의 지식그래프 **운영(저장·질의·서비스) 계층**을 RDF 트리플스토어가 아닌
> **LPG(라벨 속성 그래프) / Neo4j** 로 구현하기로 한 결정의 배경·기준·근거를 기록한다.
> 온톨로지 구축 8단계 중 **6단계(표현·구현)** 와 **8단계(배포·유지보수)** 의 기술 선택에 해당한다.
>
> | 항목 | 내용 |
> |---|---|
> | 작성 | 신동욱 대표 |
> | 관련 코드 | [`code/performance_ontology.ttl`](../code/performance_ontology.ttl) · [`code/03_deploy_neo4j.cypher`](../code/03_deploy_neo4j.cypher) · [`code/02_validate_and_query.py`](../code/02_validate_and_query.py) |
> | 함께 볼 문서 | [Neo4j 라이선스 조건·비용](neo4j-licensing.md) |

---

## 1. 결론 요약 (Executive Summary)

**설계·검증은 RDF/OWL로, 운영·서비스는 LPG(Neo4j)로 간다.** 둘 중 하나를 버리는 선택이 아니라
**계층을 나누는 선택**이다.

| 계층 | 채택 기술 | 이유 |
|---|---|---|
| **의미 설계 계층** (1~7단계) | RDF / OWL2 / Turtle / SPARQL / 추론기 | 클래스 계층·정의역/치역·이행성·역속성 같은 **의미 제약을 형식적으로 검증**할 수 있는 유일한 표준 스택 |
| **운영 서비스 계층** (8단계) | **LPG / Neo4j / Cypher** | 관계 자체에 속성을 붙일 수 있고, 개발 생산성·질의 성능·인력 확보·도구 생태계에서 **서비스 운영 비용이 압도적으로 낮음** |
| **연결 고리** | neosemantics(n10s) | 검증이 끝난 OWL 온톨로지를 **Turtle 파일 그대로** Neo4j로 이관 → 두 세계를 단절 없이 잇는다 |

핵심 근거 5줄 요약:

1. **관계에 속성을 붙일 수 있다.** 공연·전시 도메인은 "누가 어떤 배역으로 몇 회차 출연했는가"처럼
   **관계 자체가 데이터를 갖는다.** RDF에서는 이를 표현하려면 reification(구체화)으로 트리플이 3~4배 늘어난다.
2. **질의 생산성이 다르다.** 동일한 역량질문을 Cypher로 쓰면 SPARQL 대비 짧고, 개발자가 읽고 고칠 수 있다.
3. **더 이상 비표준이 아니다.** LPG 질의언어 **GQL이 2024년 4월 ISO/IEC 39075 국제표준**으로 제정되었다.
   SQL(1987) 이후 37년 만의 신규 ISO 데이터베이스 언어이며, Cypher가 그 직접적 모태다.
4. **인력·도구를 구할 수 있다.** Cypher/Neo4j 경험자 채용 시장, GraphQL·BI·시각화 연동, 관리 도구 성숙도가
   트리플스토어 대비 현저히 넓다. 지식은 결국 **유지보수되는 만큼만 가치가 있다.**
5. **버리는 것을 알고 버린다.** LPG는 OWL 추론기를 갖지 않는다. 이 손실은 **"추론은 빌드 타임에, 조회는 런타임에"**
   라는 아키텍처(§6)로 상쇄한다 — 이미 [`02_validate_and_query.py`](../code/02_validate_and_query.py)로 실증했다.

---

## 2. 배경 — 지식그래프를 담는 두 가지 그릇

지식그래프를 물리적으로 저장하는 데이터 모델은 크게 두 계열이다.

### 2.1 RDF (Resource Description Framework)

세상을 **`<주어> <술어> <목적어>` 트리플**의 집합으로 본다. 모든 요소가 URI로 전역 식별되며,
그 위에 RDFS/OWL이라는 **의미 계층**을 얹어 "무엇이 무엇의 하위 클래스인가", "이 속성은 이행적인가"를
기계가 판단할 수 있게 한다. W3C 표준이고 질의언어는 SPARQL이다.

```turtle
# 본 프로젝트 code/performance_ontology.ttl 발췌
:Cats_Musical  rdf:type       :Musical ;
               :hasTitle      "Cats" ;
               :takesPlaceAt  :NationalTheatre ;
               :hasPerformer  :JaneDoe .
```

### 2.2 LPG (Labeled Property Graph)

세상을 **노드 + 관계**로 보되, **노드와 관계 양쪽 모두에 라벨과 속성(key–value)** 을 직접 붙인다.
Neo4j·Memgraph·Amazon Neptune(LPG 모드)·TigerGraph 등이 이 계열이며 질의언어는 Cypher / GQL이다.

```cypher
// 본 프로젝트 code/03_deploy_neo4j.cypher 발췌
MERGE (cats:Performance:Musical {name:"Cats", hasTitle:"Cats", hasRating:4.5, hasDuration:150})
MERGE (jane:Artist {name:"JaneDoe", label:"Jane Doe"})
MERGE (cats)-[:HAS_PERFORMER]->(jane)
```

**같은 사실을 담지만 그릇의 모양이 다르다.** 아래 §3~§5가 그 차이가 왜 결정을 가르는지를 다룬다.

---

## 3. 정면 비교표

| 비교 축 | RDF / OWL / SPARQL | **LPG / Cypher (Neo4j)** | 본 프로젝트 판단 |
|---|---|---|---|
| **기본 단위** | 트리플 `(s, p, o)` | 속성을 가진 노드·관계 | LPG 우위 (§4.1) |
| **관계에 속성 부여** | 불가 → reification / n-ary 패턴 필요 | **네이티브 지원** | **LPG 결정적 우위** |
| **식별자** | 전역 URI (기관 간 병합에 유리) | 로컬 ID·속성 (내부 시스템에 충분) | 무승부 — 대외 공개 시 RDF 유리 |
| **스키마** | 온톨로지가 곧 스키마, 사전 정의 | 스키마리스에 가까움, 제약은 선택적 | 목적에 따라 다름 (§7) |
| **추론** | OWL 추론기(HermiT·owlrl)로 **암묵 지식 자동 도출** | **없음** — 질의/절차로 명시 계산 | **RDF 우위 → §6에서 보완** |
| **표준화** | W3C 권고 (RDF 1.1, OWL2, SPARQL 1.1) | **ISO/IEC 39075:2024 (GQL)** | 2024년 이후 **동등** |
| **질의 표현력(경로)** | 속성 경로 `:isPartOf+` | 가변 길이 경로 `-[:IS_PART_OF*1..]->` | 무승부 |
| **다중 홉 성능** | 트리플 조인 누적 → 홉이 깊을수록 비용 급증 | 인접 포인터 기반 탐색(index-free adjacency) | **LPG 우위** |
| **개발자 접근성** | 시맨틱웹 배경 필요, 학습 곡선 가파름 | SQL 경험자가 며칠 내 진입 | **LPG 우위** |
| **인력 확보** | 국내 시장 매우 얇음 | 상대적으로 넓음 | **LPG 우위** |
| **생태계 / 도구** | Protégé, Fuseki, GraphDB 등 (연구·표준 중심) | 브라우저, Bloom, GDS, GraphQL, BI 커넥터 등 (제품 중심) | **LPG 우위** |
| **분석·알고리즘** | 별도 구현 필요 | GDS 라이브러리로 중심성·커뮤니티·유사도 즉시 | **LPG 우위** |
| **데이터 교환·상호운용** | RDF 자체가 교환 포맷 | 별도 익스포트 필요 (n10s로 RDF 배출 가능) | **RDF 우위** |
| **라이선스/비용** | Fuseki·rdflib 등 Apache-2.0 중심, 사실상 무료 | CE는 GPLv3 무료 / EE·Aura는 유료 | **RDF 우위** → [별도 문서](neo4j-licensing.md) |

---

## 4. LPG를 택한 근거 — 6가지

### 4.1 근거 ①: 이 도메인은 "관계가 데이터를 갖는" 도메인이다 (결정적)

공연·전시 서비스에서 실제로 필요한 사실들:

- 배우 Jane Doe는 Cats에 **"주연"** 배역으로 **"2025-03-01 ~ 2025-06-30"** 기간 동안 출연했다.
- 관객 A는 공연 B를 **"4.5점"** 으로 **"2025-04-02"** 에 평가했다.
- 공연 C는 공연장 D에서 **"1관"** 무대를 **"18:00 회차"** 로 사용한다.

이 정보는 모두 **노드가 아니라 관계에 붙는다.**

**LPG 표현 — 관계 1개, 속성 3개:**

```cypher
MERGE (cats)-[:HAS_PERFORMER {role:"주연", from:date("2025-03-01"), to:date("2025-06-30")}]->(jane)

// 질의도 직관적이다
MATCH (p:Performance)-[r:HAS_PERFORMER]->(a:Artist)
WHERE r.role = "주연" AND r.from <= date("2025-04-01") <= r.to
RETURN p.hasTitle, a.label, r.role;
```

**RDF 표현 — reification 또는 n-ary 관계 노드가 필요:**

```turtle
# 중간 노드(Role)를 만들어야만 관계에 속성을 붙일 수 있다
:Cats_JaneDoe_Casting  rdf:type      :Casting ;
                       :castingOf    :Cats_Musical ;
                       :castingActor :JaneDoe ;
                       :roleName     "주연" ;
                       :startDate    "2025-03-01"^^xsd:date ;
                       :endDate      "2025-06-30"^^xsd:date .
:Cats_Musical  :hasCasting  :Cats_JaneDoe_Casting .
```

- 트리플 1개로 끝날 사실이 **7개의 트리플 + 인공 클래스 1개 + 인공 개체 1개**로 늘어난다.
- 도메인 모델에 존재하지 않는 `:Casting` 같은 **모델링 잡음(artificial node)** 이 생기고,
  이것이 클래스 계층과 역량질문 SPARQL 전반을 오염시킨다.
- 출연·평점·좌석·회차처럼 관계 속성이 흔한 도메인에서는 이 오버헤드가 **전 스키마에 걸쳐 곱해진다.**

> **판단** — 이 한 가지 이유만으로도 운영 저장소는 LPG여야 한다. 나머지 근거는 이 결정을 보강한다.

### 4.2 근거 ②: 질의 생산성 — 같은 역량질문, 다른 비용

본 프로젝트의 역량질문(CQ)을 두 언어로 나란히 놓으면 차이가 드러난다.

**CQ3) Cats가 소속된 모든 조직 (이행적 — 섹션을 넘어 페스티벌까지)**

```sparql
# SPARQL — code/competency_questions.sparql
PREFIX : <http://example.org/performance#>
SELECT ?org WHERE {
  :Cats_Musical :isPartOf+ ?org .
}
```

```cypher
// Cypher — code/03_deploy_neo4j.cypher
MATCH (:Performance {name:"Cats"})-[:IS_PART_OF*1..]->(org)
RETURN labels(org) AS 유형, org.label AS 소속;
```

단순 질의에서는 큰 차이가 없다. **차이는 복잡도가 올라갈 때 벌어진다** — 조건 분기, 집계, 정렬,
경로 길이 제한, 부분 경로 반환, 관계 속성 필터가 섞이면 SPARQL은 급격히 장문화되고,
Cypher는 SQL 사용자에게 여전히 읽힌다. 팀의 **평균 개발자가 유지보수할 수 있는가**가 기준이다.

### 4.3 근거 ③: GQL 국제표준 제정 — "비표준"이라는 반론의 소멸

과거 RDF를 택하는 가장 강력한 논거는 **"LPG는 W3C 같은 표준이 없어 벤더 락인된다"** 였다.
2024년 4월 이 논거의 전제가 사라졌다.

- **ISO/IEC 39075:2024 — Database languages · GQL** 이 정식 제정.
- **SQL(1987) 이후 37년 만에 나온 최초의 신규 ISO 데이터베이스 언어**이며,
  대상 데이터 모델이 명시적으로 **property graph(=LPG)** 다.
- Neo4j의 Cypher가 GQL의 직접적 모태이며, Neo4j는 Cypher를 GQL 준수 방향으로 정렬 중이다.
- Microsoft Fabric 등 타 벤더도 GQL을 채택하기 시작했다 → **이식 경로가 열려 있다.**

> **판단** — 표준 부재 리스크는 "존재하지만 관리 가능한 수준"으로 낮아졌다. 다만 §6.2의 이식성 원칙은 지킨다.

### 4.4 근거 ④: 다중 홉 탐색 성능 구조

- **RDF 트리플스토어**: 홉마다 트리플 패턴을 조인한다. 홉 수 N에 대해 중간 결과가 곱셈적으로 커질 수 있다.
- **LPG(Neo4j)**: 각 노드가 인접 관계의 물리적 포인터를 들고 있어(index-free adjacency),
  **탐색 비용이 그래프 전체 크기가 아니라 실제로 지나간 이웃 수에 비례**한다.

공연 추천("이 공연을 본 사람이 본 다른 공연 → 그 공연의 출연진 → 그 출연진의 다른 공연")처럼
**3~5홉을 실시간 응답 시간 안에** 돌아야 하는 질의가 서비스의 핵심이라면 이 구조 차이가 그대로 SLA가 된다.

### 4.5 근거 ⑤: 운영 인력과 생태계 — "유지보수 가능성"이 곧 자산 가치

| 항목 | RDF 스택 | LPG(Neo4j) 스택 |
|---|---|---|
| 채용 가능한 국내 인력 풀 | 매우 좁음 (시맨틱웹 연구 배경) | 상대적으로 넓음 (SQL→Cypher 전이 용이) |
| 시각화 | 별도 구축 | Neo4j Browser · Bloom 기본 제공 |
| 그래프 알고리즘 | 직접 구현 | **GDS 라이브러리** (PageRank·커뮤니티·유사도·임베딩) |
| 애플리케이션 연동 | SPARQL over HTTP | Bolt 드라이버 (Python·Java·JS·Go, Apache-2.0), GraphQL 라이브러리 |
| 모니터링·백업·운영 | 도구별 상이 | 제품화된 운영 도구 (일부 Enterprise 전용, [비용 문서](neo4j-licensing.md) 참조) |
| LLM / RAG 연동 | 성숙 중 | GraphRAG 레퍼런스·통합이 다수 존재 |

지식그래프의 진짜 실패 원인은 대개 모델링이 아니라 **"만든 사람이 떠난 뒤 아무도 못 고치는 상태"** 다.
운영 계층의 기술 선택은 이 리스크를 최소화하는 방향이어야 한다.

### 4.6 근거 ⑥: 가중 평가 결과

프로젝트 요구사항에 가중치를 부여해 정량 비교한 결과다. (5점 척도, 가중합)

| 평가 기준 | 가중치 | RDF/OWL | LPG/Neo4j | 가중 기여 (RDF / LPG) |
|---|:--:|:--:|:--:|:--:|
| 관계 속성 표현력 | 20% | 2 | 5 | 0.40 / **1.00** |
| 질의 생산성·가독성 | 15% | 3 | 5 | 0.45 / **0.75** |
| 다중 홉 질의 성능 | 15% | 3 | 5 | 0.45 / **0.75** |
| 추론·의미 검증 | 15% | **5** | 2 | **0.75** / 0.30 |
| 인력·생태계·유지보수 | 15% | 2 | 5 | 0.30 / **0.75** |
| 표준·이식성 | 10% | **5** | 4 | **0.50** / 0.40 |
| 라이선스·비용 | 10% | **5** | 3 | **0.50** / 0.30 |
| **합계** | 100% | | | **3.35 / 4.25** |

**LPG 4.25 : RDF 3.35.** 다만 RDF가 이긴 세 항목(추론·표준·비용)은 무시할 수 없기에,
그 항목들을 **버리지 않고 흡수하는 구조**를 §5에서 설계했다.

---

## 5. 채택 아키텍처 — RDF를 버리지 않는 하이브리드

```
[1~3단계]  도메인 이해 · 범위 결정(역량질문) · 개체 탐색
                          │
                          ▼
[4~6단계]  ┌─────────────────────────────────────────┐
 설계 계층 │  OWL2 / Turtle  ·  Protégé              │   ← 의미의 원천(source of truth)
           │  performance_ontology.ttl               │
           └─────────────────────────────────────────┘
                          │
[7단계]                   ▼   owlrl / HermiT 추론기
 검증 계층 │  이행성·역속성·정의역/치역 검증           │   ← 논리적 정합성 보증
           │  02_validate_and_query.py (추론 전/후 비교)│
                          │
                          ▼   ★ neosemantics(n10s) — Turtle 파일 그대로 임포트
[8단계]    ┌─────────────────────────────────────────┐
 운영 계층 │  Neo4j (LPG)  ·  Cypher / GQL           │   ← 서비스가 실제로 때리는 곳
           │  03_deploy_neo4j.cypher                 │
           └─────────────────────────────────────────┘
                          │
                          ▼
           애플리케이션 · 검색 · 추천 · GraphRAG
```

**핵심은 "추론을 빌드 타임에 끝내고, 결과를 LPG에 물질화(materialize)한다"는 것이다.**

1. OWL로 `:isPartOf a owl:TransitiveProperty`, `:performsIn owl:inverseOf :hasPerformer` 를 선언한다.
2. 추론기가 암묵 사실을 **명시 트리플로 전개**한다 — 이미 실측 검증되어 있다:

   | 역량질문 | 추론 전 | 추론 후 | 검증 속성 |
   |---|---|---|---|
   | Cats 소속 조직 | SummerSection | **+ SeoulArtsFestival** | 이행적 `isPartOf` |
   | 공연장 위치 | Seoul | **+ Korea** | 이행적 `isLocatedIn` |
   | Jane Doe 출연 | (없음) | **Cats** | 역속성 `performsIn` |

3. **전개가 끝난 그래프**를 n10s로 Neo4j에 적재한다 → 런타임에는 추론기 없이도 추론 결과를 조회할 수 있다.
4. 온톨로지가 바뀌면 1~3을 다시 돌린다. 즉 **온톨로지는 컴파일 대상, Neo4j는 실행 바이너리**에 해당한다.

```cypher
// code/03_deploy_neo4j.cypher — (A) n10s 경로
CREATE CONSTRAINT n10s_unique_uri IF NOT EXISTS FOR (r:Resource) REQUIRE r.uri IS UNIQUE;
CALL n10s.graphconfig.init({ handleVocabUris: "IGNORE" });
CALL n10s.rdf.import.fetch("file:///performance_ontology.ttl", "Turtle");
```

이 구조 덕분에 **"LPG는 추론을 못 한다"는 약점이 아키텍처 수준에서 무력화**된다.

---

## 6. LPG의 약점과 완화 대책

정직하게 적는다. LPG 선택으로 잃는 것과, 각각을 어떻게 막을 것인가.

| # | 약점 | 실제 영향 | 완화 대책 |
|---|---|---|---|
| 1 | **OWL 추론기 부재** | 클래스 계층·이행성·역속성이 자동 도출되지 않음 | §5의 빌드 타임 추론 + 물질화. 런타임 보완이 필요하면 가변 길이 경로(`*1..`), APOC 절차로 대체 |
| 2 | **형식적 제약 검증 부재** | 정의역/치역 위반, 카디널리티 위반을 DB가 막아주지 않음 | ① OWL 단계에서 검증(7단계) ② Neo4j 제약(`UNIQUE`, `NOT NULL`, 노드 키) 병행 ③ 적재 파이프라인에 검증 스텝 |
| 3 | **전역 식별자 부재** | 외부 기관 데이터와 자동 병합이 어려움 | n10s를 `handleVocabUris:"KEEP"` 로 운영해 URI를 노드 속성으로 보존. 대외 공개 시 n10s로 RDF 재배출 |
| 4 | **표준 성숙도** | GQL은 제정 직후이며 벤더별 구현 편차 존재 | ⓐ 표준 Cypher/GQL 문법 우선 ⓑ 벤더 전용 기능(APOC·GDS)은 **애플리케이션 코드가 아니라 별도 계층에 격리** ⓒ Turtle 원본을 항상 형상 관리 |
| 5 | **라이선스·비용** | Community는 GPLv3, Enterprise·Aura는 유료 | [Neo4j 라이선스 조건·비용](neo4j-licensing.md) 문서에서 별도 분석 |
| 6 | **벤더 락인** | Neo4j 종속 위험 | **원천(Turtle)이 벤더 중립**이므로 언제든 재구축 가능. 이것이 하이브리드 구조의 최대 보험 |

> **락인 방지 원칙 (반드시 지킬 것)**
> 1. 의미의 원천은 항상 `performance_ontology.ttl` — Neo4j는 **파생물**이다.
> 2. Neo4j를 지우고 다시 만들 수 있어야 한다. 재적재 스크립트는 항상 실행 가능 상태로 유지한다.
> 3. Neo4j에만 존재하고 Turtle에 없는 데이터가 생기면, 그 즉시 역동기화 경로를 만든다.

---

## 7. 언제 RDF를 택해야 하는가 — 반대 결정 체크리스트

본 결정은 **본 프로젝트의 요구사항에 한정**된다. 아래 중 **2개 이상 해당하면 RDF 트리플스토어를 재검토**해야 한다.

- [ ] 여러 기관·기업의 데이터를 **전역 식별자 기반으로 자동 병합**해야 한다.
- [ ] 데이터를 **LOD(Linked Open Data)로 대외 공개**하는 것이 사업 목표에 포함된다.
- [ ] **복잡한 논리 제약의 자동 추론·일관성 검사**가 런타임에 필요하다 (의료 코딩, 규제 준수 판정 등).
- [ ] 이미 확립된 **표준 온톨로지**(schema.org, FIBO, SNOMED CT, CIDOC-CRM 등)를 그대로 채용해야 한다.
- [ ] 관계에 속성이 거의 붙지 않는 **단순 분류·용어 체계(taxonomy)** 성격이 지배적이다.
- [ ] 조달·계약 요건에 **W3C 표준 준수**가 명시되어 있다.

현재 공연·전시 도메인은 위 항목 중 어느 것도 강하게 해당하지 않으며,
반대로 §4.1의 관계 속성 요구가 지배적이다 → **LPG 선택이 타당하다.**

---

## 8. 결정 사항 정리

| 항목 | 결정 |
|---|---|
| 운영 저장소 | **Neo4j (LPG)** |
| 질의 언어 | **Cypher** — 신규 코드는 GQL 호환 문법 우선 |
| 의미 원천 | **OWL2 / Turtle** (`code/performance_ontology.ttl`) — 형상관리 대상 |
| 추론 실행 시점 | **빌드 타임** (owlrl) → 결과를 Neo4j에 물질화 |
| 이관 도구 | **neosemantics(n10s)**, 대안으로 순수 Cypher 스크립트 병행 유지 |
| 재검토 시점 | 대외 데이터 공개 요구 발생 시 / 런타임 추론 요구 발생 시 / GQL 구현 성숙도 변화 시 |
| 미결 사항 | Neo4j 에디션(Community vs Enterprise vs Aura) 선택 → [별도 문서](neo4j-licensing.md) |

---

## 9. 참고 자료

- ISO/IEC 39075:2024 — *Database languages — GQL* · <https://www.iso.org/standard/76120.html>
- GQL Standards 공식 사이트 · <https://www.gqlstandards.org/>
- Neo4j, *GQL: The ISO standard for graphs has arrived* (2024-04-25) · <https://neo4j.com/blog/cypher-and-gql/cypher-path-gql/>
- W3C, *RDF 1.1 Concepts and Abstract Syntax* · <https://www.w3.org/TR/rdf11-concepts/>
- W3C, *OWL 2 Web Ontology Language Primer* · <https://www.w3.org/TR/owl2-primer/>
- Neo4j, *neosemantics (n10s)* — RDF ↔ LPG 상호운용 · <https://neo4j.com/labs/neosemantics/>
- Noy & McGuinness, *Ontology Development 101: A Guide to Creating Your First Ontology* (2001)
- 『지식그래프: AI와 온톨로지로 여는 지식혁명』 3장

---

*본 문서는 학습 프로젝트의 기술 의사결정 기록이며, 실제 도입 시에는 대상 시스템의 데이터 규모·SLA·조달 요건에 맞춘 PoC 검증을 권장한다.*
