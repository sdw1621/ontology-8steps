# [단계 8] Apache Jena Fuseki 배포 — 실전 가이드

온톨로지를 **SPARQL 엔드포인트**(웹 API)로 배포해, 검색·추천 시스템이
HTTP로 지식을 질의하고 **서버 측 추론**까지 활용하도록 만든다.

---

## 1. Fuseki 설치

1. Java 11+ 설치 확인
   ```bash
   java -version
   ```
2. [Apache Jena Fuseki 다운로드](https://jena.apache.org/download/) → `apache-jena-fuseki-x.x.x.zip` 압축 해제
3. 압축 푼 폴더로 이동

> `fuseki_config.ttl` 의 `file:///performance_ontology.ttl` 경로를
> 실제 `.ttl` 절대경로로 수정하세요. (Windows 예: `file:///C:/.../performance_ontology.ttl`)

---

## 2. 추론 켜고 서버 실행

```bash
# fuseki 폴더에서 (config에 온톨로지 + OWL 추론기 포함)
fuseki-server --config=fuseki_config.ttl
```

- 관리 콘솔: **http://localhost:3030**
- SPARQL 엔드포인트: **http://localhost:3030/performance/sparql**

`fuseki_config.ttl` 이 `OWLFBRuleReasoner` 를 켜므로, 이행·역·대칭 속성이
**서버에서 자동 추론**됩니다. (rdflib+owlrl 로컬 추론과 동일한 효과)

---

## 3. 질의 방법 3가지

### (A) 웹 UI
브라우저에서 `http://localhost:3030` → dataset `performance` → **Query** 탭에
SPARQL 붙여넣고 실행.

### (B) Python 클라이언트 (추가 설치 불필요)
```bash
python 04_sparql_client.py
```

### (C) curl
```bash
curl -G http://localhost:3030/performance/sparql \
  --data-urlencode 'query=PREFIX : <http://myperformingarts.com/ontology/performance#>
    SELECT ?org WHERE { :Cats :isPartOf ?org . }' \
  -H 'Accept: application/sparql-results+json'
```

> 추론이 켜져 있으므로 `:Cats :isPartOf ?org` 는 **SummerSection + SeoulArtsFestival**
> 을 모두 반환합니다 (이행적 추론).

---

## 4. 데이터 업로드 (config 없이 빈 서버에 적재할 때)

```bash
# 빈 서버 실행
fuseki-server --update --mem /performance

# TTL 업로드 (Graph Store Protocol)
curl -X POST -H "Content-Type: text/turtle" \
  --data-binary @performance_ontology.ttl \
  http://localhost:3030/performance/data
```

---

## 5. 운영 체크리스트 (단계 8)
- [ ] **버전 관리**: `.ttl` 을 Git으로 관리, `owl:versionInfo` 갱신
- [ ] **백업**: 트리플스토어 데이터 정기 백업
- [ ] **접근 제어**: 운영 시 update 엔드포인트 인증 설정
- [ ] **모니터링**: 질의 성능·응답시간 측정 (단계 7 애플리케이션 평가와 연계)
- [ ] **거버넌스**: 온톨로지 변경 승인 절차·책임자 지정
