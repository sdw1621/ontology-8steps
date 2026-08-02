// =============================================================
//  [단계 8] 배포 — 온톨로지를 Neo4j 그래프 DB로 이관
//  『지식그래프: AI와 온톨로지로 여는 지식혁명』 3장 8단계 방법론
//
//  두 가지 방법을 제공한다.
//   (A) neosemantics(n10s) 플러그인으로 Turtle 파일을 그대로 임포트
//   (B) 순수 Cypher 로 스키마·데이터를 직접 구성 (플러그인 불필요)
// =============================================================


// -------------------------------------------------------------
// (A) neosemantics(n10s) 로 RDF 온톨로지 직접 임포트
//     사전: Neo4j에 n10s 플러그인 설치 후 아래 실행
// -------------------------------------------------------------

// 1) 고유 제약(URI 유일성) 생성 — n10s 필수
CREATE CONSTRAINT n10s_unique_uri IF NOT EXISTS
FOR (r:Resource) REQUIRE r.uri IS UNIQUE;

// 2) 그래프 설정 초기화
CALL n10s.graphconfig.init({ handleVocabUris: "IGNORE" });

// 3) Turtle 파일 임포트 (경로는 환경에 맞게 수정)
//    로컬 파일은 file:/// , 서버 파일은 import 폴더 기준
CALL n10s.rdf.import.fetch(
  "file:///performance_ontology.ttl", "Turtle"
);
// → 임포트 후 클래스/인스턴스/관계가 노드·관계로 적재된다.


// -------------------------------------------------------------
// (B) 순수 Cypher 로 스키마·데이터 구성 (n10s 없이)
//     책 pp.102~103 의 Neo4j 스키마 예시를 구현
// -------------------------------------------------------------

// 노드: 클래스 라벨 + 인스턴스
MERGE (cats:Performance:Musical {name:"Cats", hasTitle:"Cats", hasRating:4.5, hasDuration:150})
MERGE (nt:Venue {name:"NationalTheatre", label:"National Theatre"})
MERGE (jane:Artist {name:"JaneDoe", label:"Jane Doe"})
MERGE (trevor:Artist {name:"TrevorNunn", label:"Trevor Nunn"})
MERGE (seoul:City {name:"Seoul", label:"서울"})
MERGE (korea:Country {name:"Korea", label:"대한민국"})
MERGE (summerSec:Section {name:"SummerSection", label:"여름 섹션"})
MERGE (festival:Festival {name:"SeoulArtsFestival", label:"서울 예술 페스티벌"})

// 관계: 객체 속성을 그래프 관계로 표현
MERGE (cats)-[:TAKES_PLACE_AT]->(nt)
MERGE (cats)-[:HAS_PERFORMER]->(jane)
MERGE (cats)-[:HAS_DIRECTOR]->(trevor)
MERGE (cats)-[:IS_PART_OF]->(summerSec)
MERGE (summerSec)-[:IS_PART_OF]->(festival)
MERGE (nt)-[:IS_LOCATED_IN]->(seoul)
MERGE (seoul)-[:IS_LOCATED_IN]->(korea);


// -------------------------------------------------------------
// (C) 배포 후 역량질문 — Cypher 로 재현
//     Neo4j 는 가변 길이 경로(*)로 이행적 관계를 질의한다.
// -------------------------------------------------------------

// CQ1) Jane Doe가 출연한 공연
MATCH (a:Artist {name:"JaneDoe"})<-[:HAS_PERFORMER]-(p:Performance)
RETURN p.hasTitle AS 공연;

// CQ3) [이행적] Cats가 소속된 모든 조직 (섹션·페스티벌)
//      SPARQL 의 TransitiveProperty ↔ Cypher 의 가변 길이 경로 *1..
MATCH (:Performance {name:"Cats"})-[:IS_PART_OF*1..]->(org)
RETURN labels(org) AS 유형, org.label AS 소속;

// CQ4) [이행적] National Theatre가 위치한 모든 지역 (도시·국가)
MATCH (:Venue {name:"NationalTheatre"})-[:IS_LOCATED_IN*1..]->(place)
RETURN labels(place) AS 유형, place.label AS 지역;
