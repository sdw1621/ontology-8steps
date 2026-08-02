"""
=============================================================
 [단계 4·5·6] 온톨로지를 코드로 구축하기 — rdflib 프로그래밍 버전
 『지식그래프: AI와 온톨로지로 여는 지식혁명』 3장 8단계 방법론

 performance_ontology.ttl 과 동일한 온톨로지를 파이썬으로 단계별로
 생성하고 Turtle 파일(performance_ontology_generated.ttl)로 저장한다.

 실행:  python 01_build_ontology.py
 필요:  pip install rdflib
=============================================================
"""
from rdflib import Graph, Namespace, Literal, BNode
from rdflib.namespace import RDF, RDFS, OWL, XSD

# 네임스페이스 정의 (단계 6: URI 명명 규칙)
PERF = Namespace("http://myperformingarts.com/ontology/performance#")

g = Graph()
g.bind("", PERF)      # 기본 네임스페이스
g.bind("owl", OWL)
g.bind("rdfs", RDFS)
g.bind("xsd", XSD)

# 온톨로지 헤더
onto = PERF["http://myperformingarts.com/ontology/performance"]
g.add((PERF[""], RDF.type, OWL.Ontology))
g.add((PERF[""], OWL.versionInfo, Literal("1.0.0")))


# ---------------------------------------------------------
# [단계 4] 클래스 정의 + 계층 구조
# ---------------------------------------------------------
def add_class(name, label, parent=None):
    g.add((PERF[name], RDF.type, OWL.Class))
    g.add((PERF[name], RDFS.label, Literal(label, lang="ko")))
    if parent:
        g.add((PERF[name], RDFS.subClassOf, PERF[parent]))

add_class("Performance", "공연")
add_class("Musical", "뮤지컬", "Performance")
add_class("Concert", "콘서트", "Performance")
add_class("Opera",   "오페라", "Performance")
add_class("Play",    "연극",   "Performance")
add_class("Exhibition", "전시")
add_class("ArtExhibition", "미술 전시", "Exhibition")
add_class("Place", "장소")
add_class("Venue",   "공연장", "Place")
add_class("City",    "도시",   "Place")
add_class("Country", "국가",   "Place")
for n, l in [("Artist", "아티스트"), ("Ticket", "티켓"), ("Genre", "장르"),
             ("Section", "섹션"), ("Festival", "페스티벌"),
             ("ProductionCompany", "제작사"), ("Curator", "큐레이터")]:
    add_class(n, l)


# ---------------------------------------------------------
# [단계 4] 데이터 속성 (DatatypeProperty)
# ---------------------------------------------------------
def add_data_prop(name, label, rng, domain=None):
    g.add((PERF[name], RDF.type, OWL.DatatypeProperty))
    g.add((PERF[name], RDFS.label, Literal(label, lang="ko")))
    g.add((PERF[name], RDFS.range, rng))
    if domain:
        g.add((PERF[name], RDFS.domain, PERF[domain]))

add_data_prop("hasTitle", "제목", XSD.string)
add_data_prop("hasDuration", "러닝타임(분)", XSD.integer, "Performance")
add_data_prop("hasRating", "관객 평점", XSD.decimal, "Performance")
add_data_prop("performanceDate", "공연일", XSD.date, "Performance")
add_data_prop("openingDate", "개막일", XSD.date, "Exhibition")
add_data_prop("hasPrice", "가격", XSD.decimal, "Ticket")


# ---------------------------------------------------------
# [단계 4·5] 객체 속성 (ObjectProperty) + 논리적 특성
# ---------------------------------------------------------
def add_obj_prop(name, label, domain=None, rng=None, characteristics=None):
    g.add((PERF[name], RDF.type, OWL.ObjectProperty))
    g.add((PERF[name], RDFS.label, Literal(label, lang="ko")))
    if domain:
        g.add((PERF[name], RDFS.domain, PERF[domain]))
    if rng:
        g.add((PERF[name], RDFS.range, PERF[rng]))
    for c in (characteristics or []):
        g.add((PERF[name], RDF.type, c))   # 예: OWL.TransitiveProperty

add_obj_prop("takesPlaceAt", "공연 장소", "Performance", "Venue")
add_obj_prop("hasGenre", "장르", "Performance", "Genre")
add_obj_prop("producedBy", "제작사", "Performance", "ProductionCompany")
add_obj_prop("curatedBy", "기획 큐레이터", "Exhibition", "Curator")

# 함수적 속성 — 감독은 최대 1명
add_obj_prop("hasDirector", "감독", "Performance", "Artist",
             characteristics=[OWL.FunctionalProperty])

# 역 속성 — hasPerformer ↔ performsIn
add_obj_prop("hasPerformer", "출연 아티스트", "Performance", "Artist")
add_obj_prop("performsIn", "출연 공연", "Artist", "Performance")
g.add((PERF["hasPerformer"], OWL.inverseOf, PERF["performsIn"]))

# 이행적 속성 — 장소 포함, 소속
add_obj_prop("isLocatedIn", "위치", "Place", "Place",
             characteristics=[OWL.TransitiveProperty])
add_obj_prop("isPartOf", "소속", characteristics=[OWL.TransitiveProperty])

# 대칭적 속성 — 유사 공연
add_obj_prop("isSimilarTo", "유사 공연", "Performance", "Performance",
             characteristics=[OWL.SymmetricProperty])

# 카디널리티 제약 — 모든 뮤지컬은 최소 1명 출연 (blank node Restriction)
r = BNode()
g.add((r, RDF.type, OWL.Restriction))
g.add((r, OWL.onProperty, PERF["hasPerformer"]))
g.add((r, OWL.minCardinality, Literal(1, datatype=XSD.nonNegativeInteger)))
g.add((PERF["Musical"], RDFS.subClassOf, r))


# ---------------------------------------------------------
# [단계 6] 인스턴스(개체) 생성 — ABox
# ---------------------------------------------------------
def inst(name, cls, label=None):
    g.add((PERF[name], RDF.type, PERF[cls]))
    if label:
        g.add((PERF[name], RDFS.label, Literal(label)))

# 장르 · 아티스트
inst("Musical_G", "Genre", "뮤지컬"); inst("Comedy", "Genre", "코미디")
inst("Classical", "Genre", "클래식")
inst("JaneDoe", "Artist", "Jane Doe"); inst("TrevorNunn", "Artist", "Trevor Nunn")

# 장소 계층
inst("NationalTheatre", "Venue", "National Theatre")
inst("SeoulArtsCenter", "Venue", "예술의전당")
inst("Seoul", "City", "서울"); inst("Korea", "Country", "대한민국")
g.add((PERF["NationalTheatre"], PERF["isLocatedIn"], PERF["Seoul"]))
g.add((PERF["SeoulArtsCenter"], PERF["isLocatedIn"], PERF["Seoul"]))
g.add((PERF["Seoul"], PERF["isLocatedIn"], PERF["Korea"]))

# 소속 계층
inst("SummerSection", "Section", "여름 섹션")
inst("SeoulArtsFestival", "Festival", "서울 예술 페스티벌")
g.add((PERF["SummerSection"], PERF["isPartOf"], PERF["SeoulArtsFestival"]))

# 공연 1: Cats
inst("Cats", "Musical")
g.add((PERF["Cats"], PERF["hasTitle"], Literal("Cats", datatype=XSD.string)))
g.add((PERF["Cats"], PERF["hasDuration"], Literal(150)))
g.add((PERF["Cats"], PERF["hasRating"], Literal("4.5", datatype=XSD.decimal)))
g.add((PERF["Cats"], PERF["performanceDate"], Literal("2024-07-20", datatype=XSD.date)))
g.add((PERF["Cats"], PERF["takesPlaceAt"], PERF["NationalTheatre"]))
g.add((PERF["Cats"], PERF["hasPerformer"], PERF["JaneDoe"]))
g.add((PERF["Cats"], PERF["hasDirector"], PERF["TrevorNunn"]))
g.add((PERF["Cats"], PERF["hasGenre"], PERF["Musical_G"]))
g.add((PERF["Cats"], PERF["isPartOf"], PERF["SummerSection"]))
g.add((PERF["Cats"], PERF["isSimilarTo"], PERF["SummerConcert"]))

# 공연 2: Summer Classics (콘서트)
inst("SummerConcert", "Concert")
g.add((PERF["SummerConcert"], PERF["hasTitle"], Literal("Summer Classics", datatype=XSD.string)))
g.add((PERF["SummerConcert"], PERF["hasRating"], Literal("4.8", datatype=XSD.decimal)))
g.add((PERF["SummerConcert"], PERF["takesPlaceAt"], PERF["SeoulArtsCenter"]))
g.add((PERF["SummerConcert"], PERF["hasGenre"], PERF["Classical"]))

# 공연 3: Laugh Riot (코미디, 평점 4.2)
inst("LaughRiot", "Play")
g.add((PERF["LaughRiot"], PERF["hasTitle"], Literal("Laugh Riot", datatype=XSD.string)))
g.add((PERF["LaughRiot"], PERF["hasRating"], Literal("4.2", datatype=XSD.decimal)))
g.add((PERF["LaughRiot"], PERF["hasGenre"], PERF["Comedy"]))

# 공연 4: Dull Comedy (코미디, 평점 3.5 — 필터 제외 대상)
inst("DullComedy", "Play")
g.add((PERF["DullComedy"], PERF["hasTitle"], Literal("Dull Comedy", datatype=XSD.string)))
g.add((PERF["DullComedy"], PERF["hasRating"], Literal("3.5", datatype=XSD.decimal)))
g.add((PERF["DullComedy"], PERF["hasGenre"], PERF["Comedy"]))


# ---------------------------------------------------------
# [전시 도메인 확장] 클래스 · 속성 · 인스턴스
# ---------------------------------------------------------
add_class("Artwork", "작품")
add_obj_prop("heldAt", "전시 장소", "Exhibition", "Venue")
add_obj_prop("featuresWork", "전시 작품", "Exhibition", "Artwork")
add_obj_prop("createdBy", "작가", "Artwork", "Artist")
add_data_prop("admissionFee", "입장료", XSD.decimal, "Exhibition")

inst("KimCurator", "Curator", "김큐레이터")
inst("Monet", "Artist", "Claude Monet")
inst("Picasso", "Artist", "Pablo Picasso")
inst("SeoulMuseum", "Venue", "서울시립미술관")
g.add((PERF["SeoulMuseum"], PERF["isLocatedIn"], PERF["Seoul"]))
inst("WaterLilies", "Artwork", "수련")
g.add((PERF["WaterLilies"], PERF["createdBy"], PERF["Monet"]))
inst("Guernica", "Artwork", "게르니카")
g.add((PERF["Guernica"], PERF["createdBy"], PERF["Picasso"]))

inst("MonetExhibition", "ArtExhibition")
g.add((PERF["MonetExhibition"], PERF["hasTitle"], Literal("모네 특별전", datatype=XSD.string)))
g.add((PERF["MonetExhibition"], PERF["openingDate"], Literal("2024-09-01", datatype=XSD.date)))
g.add((PERF["MonetExhibition"], PERF["admissionFee"], Literal("15000", datatype=XSD.decimal)))
g.add((PERF["MonetExhibition"], PERF["heldAt"], PERF["SeoulMuseum"]))
g.add((PERF["MonetExhibition"], PERF["curatedBy"], PERF["KimCurator"]))
g.add((PERF["MonetExhibition"], PERF["featuresWork"], PERF["WaterLilies"]))

inst("PicassoExhibition", "ArtExhibition")
g.add((PERF["PicassoExhibition"], PERF["hasTitle"], Literal("피카소 회고전", datatype=XSD.string)))
g.add((PERF["PicassoExhibition"], PERF["openingDate"], Literal("2024-10-15", datatype=XSD.date)))
g.add((PERF["PicassoExhibition"], PERF["admissionFee"], Literal("18000", datatype=XSD.decimal)))
g.add((PERF["PicassoExhibition"], PERF["heldAt"], PERF["SeoulMuseum"]))
g.add((PERF["PicassoExhibition"], PERF["curatedBy"], PERF["KimCurator"]))
g.add((PERF["PicassoExhibition"], PERF["featuresWork"], PERF["Guernica"]))


# ---------------------------------------------------------
# [단계 6] 표준 형식으로 직렬화 (Turtle)
# ---------------------------------------------------------
if __name__ == "__main__":
    out = "performance_ontology_generated.ttl"
    g.serialize(destination=out, format="turtle")
    print(f"[OK] 트리플 {len(g)}개 생성 → {out}")
    print("     클래스/속성/인스턴스가 포함된 OWL2 온톨로지가 저장되었습니다.")
