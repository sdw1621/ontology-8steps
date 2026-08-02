# 온톨로지 구축 8단계 — 지식그래프 프로젝트

공연·전시 서비스를 예시로 배우는 **지식그래프 온톨로지 구축 8단계 방법론** 학습 프로젝트입니다.
『지식그래프: AI와 온톨로지로 여는 지식혁명』 3장 · Ontology Development 101 (Noy, 2001) 기반.

## 🔗 바로가기 (GitHub Pages)

| 콘텐츠 | 설명 |
|--------|------|
| **[🎮 지식그래프 놀이터 (시뮬레이터)](playground.html)** | 초등학생도 이해하는 인터랙티브 학습 — 트리플 만들기·추론 마법·용어사전·품질 검사관 |
| **[📊 발표 슬라이드 (17장)](deck.html)** | 8단계 방법론 + 코드 구현까지, 방향키/클릭 네비게이션 |
| **[📄 방법론 정리 문서](ontology-methodology.md)** | 8단계 전체 정리 + 플로우차트 + 코드 예시 |
| **[💻 실행 가능한 코드](code/)** | OWL/Turtle·rdflib·SPARQL·추론 검증·Fuseki·Neo4j·Protégé |

> Pages가 활성화되면 위 링크는 `https://<사용자>.github.io/<저장소>/` 에서 열립니다.

## 📁 코드 (`code/`)

| 파일 | 단계 | 설명 |
|------|:---:|------|
| `performance_ontology.ttl` | 4·5·6 | 공연·전시 온톨로지 (OWL2/Turtle) |
| `01_build_ontology.py` | 4·5·6 | rdflib로 온톨로지 프로그래밍 구축 |
| `competency_questions.sparql` | 2·7 | 역량질문 SPARQL |
| `02_validate_and_query.py` | 7 | owlrl 추론 + 역량질문 검증 (추론 전/후 비교) |
| `03_deploy_neo4j.cypher` | 6·8 | Neo4j/neosemantics 이관 |
| `04_sparql_client.py` · `fuseki_config.ttl` · `05_Fuseki_배포가이드.md` | 8 | Fuseki SPARQL 엔드포인트 배포 |
| `06_Protege_실습가이드.md` | 6·7 | Protégé GUI 실습 |

### 실행
```bash
cd code
pip install -r requirements.txt
python 02_validate_and_query.py   # 추론 전/후 역량질문 결과 비교
```

## ✅ 검증 (실측)
`02_validate_and_query.py` 실행 시 추론 전에는 명시 사실만, 추론 후에는 암묵적 지식이 자동 도출됩니다.

| 역량질문 | 추론 전 | 추론 후 | 검증 속성 |
|----------|---------|---------|-----------|
| Cats 소속 조직 | SummerSection | + SeoulArtsFestival | 이행적 isPartOf |
| 공연장 위치 | Seoul | + Korea | 이행적 isLocatedIn |
| 모네 특별전 위치 | Seoul | + Korea | heldAt + 이행 |
| Jane Doe 출연 | (없음) | Cats | 역속성 performsIn |

## 8단계 요약
1. 도메인 이해 → 2. 범위 결정(역량질문) → 3. 개체 탐색 → 4. 클래스·속성 정의 →
5. 관계 정의(논리특성·제약) → 6. 표현·구현(OWL2/Protégé) → 7. 검증·평가(추론기) → 8. 배포·유지보수(SPARQL·거버넌스)

## ⚖️ 라이선스 / 저작권
- 코드·슬라이드·시뮬레이터·정리문서는 학습 목적 산출물입니다.
- 원서(스캔 PDF)는 저작권 보호 대상으로 이 저장소에 **포함하지 않았습니다.**

---
🤖 Generated with [Claude Code](https://claude.com/claude-code)
