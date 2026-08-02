"""
=============================================================
 [단계 8] 배포된 SPARQL 엔드포인트에 HTTP로 질의하기
 Apache Jena Fuseki 서버(http://localhost:3030)가 실행 중이어야 한다.

 표준 라이브러리(urllib)만 사용 — 추가 설치 불필요.
 실행:  python 04_sparql_client.py
=============================================================
"""
import json
import urllib.parse
import urllib.request

ENDPOINT = "http://localhost:3030/performance/sparql"

QUERIES = {
    "CQ1  Jane Doe 출연 공연": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?title WHERE { ?p :hasPerformer :JaneDoe ; :hasTitle ?title . }
    """,
    "CQ3  [서버 추론] Cats 소속 조직 (이행적)": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?org WHERE { :Cats :isPartOf ?org . }
    """,
    "CQ4  [서버 추론] National Theatre 위치 (이행적)": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?place WHERE { :NationalTheatre :isLocatedIn ?place . }
    """,
    "CQ7  [전시] 김큐레이터 기획 전시": """
        PREFIX : <http://myperformingarts.com/ontology/performance#>
        SELECT ?title ?fee WHERE {
            ?ex :curatedBy :KimCurator ; :hasTitle ?title ; :admissionFee ?fee .
        } ORDER BY ?fee
    """,
}


def sparql(query):
    """SPARQL SELECT 질의를 HTTP GET으로 전송하고 JSON 결과를 반환"""
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": query})
    req = urllib.request.Request(url, headers={"Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rows(result):
    out = []
    vs = result["head"]["vars"]
    for b in result["results"]["bindings"]:
        out.append(" · ".join(b[v]["value"].split("#")[-1] for v in vs if v in b))
    return out


def main():
    print(f"엔드포인트: {ENDPOINT}\n")
    for title, q in QUERIES.items():
        try:
            answers = rows(sparql(q))
            print(f"▶ {title}\n   → {'  '.join(answers) if answers else '(응답 없음)'}\n")
        except Exception as e:
            print(f"▶ {title}\n   ! 오류: {e}")
            print("   (Fuseki 서버가 실행 중인지 확인하세요: fuseki-server --config=fuseki_config.ttl)\n")


if __name__ == "__main__":
    main()
