# 온톨로지 구축 8단계 — 단계별 코드 구현

『지식그래프: AI와 온톨로지로 여는 지식혁명』 3장의 **공연/전시 온톨로지 8단계 방법론**을
실제로 실행 가능한 코드로 구현한 예제입니다. (Ontology Development 101 기반)

---

## 📁 파일 구성

| 파일 | 대응 단계 | 설명 |
|------|-----------|------|
| `performance_ontology.ttl` | **4·5·6** | 손으로 작성한 OWL2 온톨로지 (클래스·속성·관계·인스턴스) |
| `01_build_ontology.py` | **4·5·6** | 같은 온톨로지를 rdflib로 프로그래밍 구축 → TTL 생성 |
| `competency_questions.sparql` | **2·7** | 역량 질문(Competency Questions)을 SPARQL로 정의 |
| `02_validate_and_query.py` | **7** | owlrl 추론 적용 + 역량질문 실행 (추론 전/후 비교) |
| `03_deploy_neo4j.cypher` | **6·8** | Neo4j/neosemantics 이관 + Cypher 역량질문 |
| `04_sparql_client.py` | **8** | 배포된 Fuseki 엔드포인트에 HTTP 질의 (urllib) |
| `fuseki_config.ttl` | **8** | Fuseki 서비스 설정 (OWL 추론기 ON) |
| `05_Fuseki_배포가이드.md` | **8** | Apache Jena Fuseki 실전 배포 가이드 |
| `06_Protege_실습가이드.md` | **6·7** | Protégé GUI로 열기·편집·추론 실습 |
| `requirements.txt` | — | 의존성 (rdflib, owlrl) |

> 온톨로지는 공연 + **전시(Exhibition) 도메인**까지 확장되어 있습니다.
> (Artwork·featuresWork·큐레이터·모네/피카소 전시 인스턴스, 역량질문 CQ7~CQ9)

---

## 🚀 실행 방법

```bash
# 1) 의존성 설치
pip install -r requirements.txt

# 2) [단계 4·5·6] 온톨로지 프로그래밍 구축 → performance_ontology_generated.ttl 생성
python 01_build_ontology.py

# 3) [단계 7] 추론 + 역량질문 검증 (핵심)
python 02_validate_and_query.py
```

> Windows 터미널에서 한글이 깨지면 `set PYTHONIOENCODING=utf-8` 후 실행하세요.

---

## 🧩 8단계 ↔ 코드 매핑

| 단계 | 방법론 | 코드에서의 구현 |
|:---:|--------|-----------------|
| **1** 도메인 이해 | 개념·용어 파악 | (설계 단계 — 용어 목록이 클래스/속성의 입력이 됨) |
| **2** 범위 결정 | 역량 질문 정의 | `competency_questions.sparql` 의 CQ1~CQ6 |
| **3** 개체 탐색 | 핵심 용어 목록화 | `01_build_ontology.py` 의 클래스/개체 목록 |
| **4** 클래스·속성 | `owl:Class`, 데이터/객체 속성, domain/range | `.ttl` [단계 4] 블록 · `add_class/add_*_prop()` |
| **5** 관계 정의 | 이행·역·대칭·함수 속성, 카디널리티 | `.ttl` [단계 5] 블록 · `characteristics=[...]` |
| **6** 표현·구현 | OWL2/Turtle 직렬화, 인스턴스 생성 | `g.serialize()` · ABox 블록 |
| **7** 검증·평가 | 추론기(OWL RL) · 역량질문 응답 | `02_validate_and_query.py` |
| **8** 배포·유지보수 | 트리플스토어/그래프DB·버전 | `03_deploy_neo4j.cypher` · `owl:versionInfo` |

---

## ✅ 검증 결과 (실측)

`02_validate_and_query.py` 실행 시, **추론 전에는 명시된 사실만** 나오지만
**추론 후에는 암묵적 지식이 자동 도출**됩니다.

| 역량질문 | 추론 전 | 추론 후 | 검증 속성 |
|----------|---------|---------|-----------|
| CQ3 Cats 소속 조직 | SummerSection | SummerSection, **SeoulArtsFestival** | 이행적 `isPartOf` |
| CQ4 공연장 위치 | Seoul | Seoul, **Korea** | 이행적 `isLocatedIn` |
| CQ5 Jane Doe 출연 공연 | (없음) | **Cats** | 역 속성 `performsIn` |
| CQ6 유사 공연 | (없음) | **Cats** | 대칭 `isSimilarTo` |

> 이것이 단계 5(관계 정의)와 단계 7(검증)의 핵심 — **추론 엔진이 명시적으로
> 입력하지 않은 지식까지 자동으로 도출**한다는 것을 실제로 보여줍니다.

---

## 🔧 실무 확장 아이디어
- **Protégé** 로 `performance_ontology.ttl` 을 열어 시각적으로 편집 (단계 6)
- **HermiT/Pellet** 추론기로 일관성 위반 자동 탐지 (단계 7)
- **SPARQL 엔드포인트**(Fuseki 등)에 배포해 웹 검색/추천 연동 (단계 8)
- **Git** 으로 온톨로지 버전 관리, **ODK** 로 릴리즈 자동화 (단계 8)
