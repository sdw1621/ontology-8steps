"""
=============================================================
 [단계 7] 검증 및 평가 — 추론 + 역량질문(SPARQL) 실행
 『지식그래프: AI와 온톨로지로 여는 지식혁명』 3장 8단계 방법론

 1) performance_ontology.ttl 로드
 2) 추론(reasoning) 전 역량질문 실행 → 명시된 사실만 반환
 3) owlrl OWL RL 추론기 적용 (이행·역·대칭 속성 자동 도출)
 4) 추론 후 역량질문 재실행 → 암묵적 지식이 명시적 지식으로 도출됨을 확인

 실행:  python 02_validate_and_query.py
 필요:  pip install rdflib owlrl
=============================================================
"""
from rdflib import Graph, Namespace
import owlrl

PERF = Namespace("http://myperformingarts.com/ontology/performance#")

# 역량질문 (competency_questions.sparql 와 동일)
QUERIES = {
    "CQ1  배우 Jane Doe가 출연한 공연": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?title WHERE { ?perf :hasPerformer :JaneDoe ; :hasTitle ?title . }
    """,
    "CQ2  평점 4.0 이상 코미디 공연": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?title ?rating WHERE {
            ?p :hasGenre :Comedy ; :hasRating ?rating ; :hasTitle ?title .
            FILTER (?rating >= 4.0)
        } ORDER BY DESC(?rating)
    """,
    "CQ3  [추론] Cats가 소속된 모든 조직 (이행적 isPartOf)": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?org WHERE { :Cats :isPartOf ?org . }
    """,
    "CQ4  [추론] National Theatre가 위치한 모든 지역 (이행적 isLocatedIn)": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?place WHERE { :NationalTheatre :isLocatedIn ?place . }
    """,
    "CQ5  [추론] Jane Doe가 출연하는 공연 (역 속성 performsIn)": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?perf WHERE { :JaneDoe :performsIn ?perf . }
    """,
    "CQ6  [추론] Summer Classics와 유사한 공연 (대칭 isSimilarTo)": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?similar WHERE { :SummerConcert :isSimilarTo ?similar . }
    """,
    "CQ7  [전시] 김큐레이터가 기획한 전시와 입장료": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?title ?fee WHERE {
            ?ex :curatedBy :KimCurator ; :hasTitle ?title ; :admissionFee ?fee .
        } ORDER BY ?fee
    """,
    "CQ8  [전시] 작품 '수련'을 전시하는 전시회": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?title WHERE { ?ex :featuresWork :WaterLilies ; :hasTitle ?title . }
    """,
    "CQ9  [전시·추론] 모네 특별전이 열리는 장소가 위치한 모든 지역": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?place WHERE {
            :MonetExhibition :heldAt ?venue . ?venue :isLocatedIn ?place .
        }
    """,
}


def local(term):
    """URI에서 로컬 이름만 추출해 보기 좋게 출력"""
    s = str(term)
    return s.split("#")[-1] if "#" in s else s


def run_all(graph, phase):
    print(f"\n{'='*60}\n  {phase}  (트리플 {len(graph)}개)\n{'='*60}")
    for title, q in QUERIES.items():
        rows = list(graph.query(q))
        answers = [" · ".join(local(v) for v in row) for row in rows]
        status = "  ".join(answers) if answers else "(응답 없음)"
        print(f"\n▶ {title}\n   → {status}")


def main():
    g = Graph()
    g.parse("performance_ontology.ttl", format="turtle")

    # ---- 추론 전 ----
    run_all(g, "[1] 추론 전 (Before Reasoning) — 명시된 사실만")

    # ---- OWL RL 추론 적용 (단계 7 핵심) ----
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)

    # ---- 추론 후 ----
    run_all(g, "[2] 추론 후 (After Reasoning) — 암묵적 지식 자동 도출")

    print(f"\n{'='*60}")
    print("  [검증 결과] CQ3~CQ6 이 추론 후 새로운 답을 반환하면 성공.")
    print("  이행적(isPartOf/isLocatedIn)·역(performsIn)·대칭(isSimilarTo)")
    print("  속성이 추론 엔진에 의해 정상 작동함을 의미합니다.")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
