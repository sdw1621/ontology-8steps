# Neo4j 라이선스 조건 · 비용 분석

> **문서 목적** — [LPG 선택 근거](lpg-rationale.md)에 따라 운영 저장소를 Neo4j로 결정한 뒤,
> **어떤 에디션을 어떤 라이선스로, 얼마에 쓸 것인가**를 판단하기 위한 자료.
> 온톨로지 구축 8단계 중 **8단계(배포·유지보수)** 의 조달·법무 검토에 해당한다.
>
> | 항목 | 내용 |
> |---|---|
> | 작성 | 신동욱 대표 |
> | 기준일 | **2026-08-19** |
> | 함께 볼 문서 | [LPG를 택한 근거](lpg-rationale.md) |
>
> ⚠️ **면책 고지** — 본 문서는 공개 자료를 정리한 **의사결정 참고용**이며 법률 자문이 아니다.
> 가격은 벤더 정책에 따라 수시로 변경되고 국가·계약 조건별로 다르다.
> **금액이 걸린 결정은 §9의 체크리스트로 Neo4j 영업 및 사내 법무 확인을 거친 뒤 확정할 것.**
> 아래 표기 규칙을 따른다 — **[공식]** Neo4j 공식 자료 / **[추정]** 제3자 집계·업계 추정치(구속력 없음).

---

## 1. 결론 요약 (Executive Summary)

| 단계 | 권고안 | 라이선스 | 예상 비용 |
|---|---|---|---|
| **학습 · 시연** (현재) | **AuraDB Free** 또는 **Community Edition** | 무료 / GPLv3 | **₩0** |
| **PoC · 개발** | **Enterprise Edition + 개발자 라이선스**(비운영) | Neo4j Developer(무료, 비상용) | **₩0** |
| **소규모 운영** | **AuraDB Professional** | 구독 | **[공식] $65/GB/월~** (8GB 기준 약 $520/월) |
| **본격 운영 (HA·SLA 필요)** | **AuraDB Business Critical** | 구독 | **[공식] $146/GB/월~** (최소 2GB) |
| **온프레미스 필수** | **Enterprise Edition 자체 호스팅** | 상용 계약 | **[추정] 연 $20,000~$40,000+** (별도 견적) |

**핵심 판단 3줄**

1. **학습·PoC 구간은 실질적으로 무료다.** Community Edition(GPLv3)과 Enterprise 개발자 라이선스로
   본 프로젝트 범위(§2 참조)는 비용 없이 전부 소화된다. **지금 당장 지출 결정을 할 필요가 없다.**
2. **GPLv3 리스크는 "어떻게 붙이는가"에 달려 있다.** 애플리케이션을 **Bolt 프로토콜로 별도 프로세스에서
   접속**시키면 실무상 안전하다. **Java 임베디드 모드로 링크하면 파급 위험이 생긴다** (§3.3 — 가장 중요한 절).
3. **비용의 분기점은 "고가용성이 필요한 순간"이다.** RBAC·클러스터링·온라인 백업이 필요해지는 시점이
   곧 유료 전환 시점이며, 그 전까지는 Community로 버틸 수 있다 (§4 기능 제약표).

---

## 2. 라이선스 체계 지도

Neo4j는 **오픈 코어(open core)** 모델이다. 하나의 제품이 아니라 **세 갈래**로 갈린다.

```
Neo4j
├── Community Edition (CE)  ── GPLv3 (오픈소스, 무료)
│      └ 핵심 그래프 엔진 · Cypher · 단일 인스턴스
│
├── Enterprise Edition (EE) ── 상용 라이선스 (유료)
│      ├ Neo4j Commercial License        : 운영 사용 (유료 계약)
│      ├ Neo4j Evaluation License        : 평가 (30일 체험)
│      ├ Neo4j Developer License         : 내부 · 비운영 개발 (무료)
│      ├ Neo4j Educational License       : 대학의 교육 · 학습 (무료)
│      └ Fair Trade / 공익 프로젝트 라이선스 : 선별 승인 (무료)
│
└── Aura (Neo4j 관리형 클라우드) ── 구독 (SaaS)
       ├ AuraDB Free              : $0
       ├ AuraDB Professional      : $65/GB/월~
       ├ AuraDB Business Critical : $146/GB/월~ (최소 2GB)
       └ AuraDB Virtual Dedicated Cloud (VDC) : 별도 견적
```

**연혁상 유의점 [공식]**
Neo4j 3.5 이전에는 Enterprise 소스가 GitHub에 AGPLv3(이후 AGPLv3 + Commons Clause)로 공개되어 있었으나,
**3.5 정식 출시부터 Enterprise 전용 코드는 GitHub에 공개되지 않으며 상용 라이선스로만 제공**된다.
따라서 오래된 블로그·스택오버플로 답변의 "EE는 AGPL이다"라는 서술은 **현재 유효하지 않다.**
현재 GitHub `neo4j/neo4j` 저장소가 명시하는 바는 다음과 같다 —
*"Neo4j Community Edition is an open source product licensed under GPLv3.
Neo4j Enterprise Edition includes additional closed-source components ... requires a commercial license."*

---

## 3. Community Edition — GPLv3 상세 검토

### 3.1 무엇이 허용되는가

GPLv3는 **사용 자체에는 아무 제약이 없다.**

- ✅ 상용 서비스에 사용 — **가능** (사업적 이용 제한 없음)
- ✅ 사내 시스템 구축 — **가능**
- ✅ 클라우드에 올려 운영 — **가능**
- ✅ 인스턴스 수 · 데이터 규모 제한 — **없음**
- ✅ 라이선스 비용 — **₩0**

Neo4j 측의 공식 입장도 동일하다 — *"We chose GPL because it means that Neo4j Community Edition
can be used for free with your project: whether in the cloud or behind the firewall."*

### 3.2 무엇이 의무인가

GPLv3의 copyleft 의무는 **"배포(distribution)"가 발생할 때** 작동한다.

| 상황 | 소스 공개 의무 | 설명 |
|---|:---:|---|
| 사내에서만 운영 | **없음** | 외부 배포가 아니다 |
| SaaS로 서비스 제공 (네트워크 접근만 허용) | **없음** | GPLv3는 AGPL과 달리 **네트워크 제공을 배포로 보지 않는다** |
| Neo4j 바이너리를 고객사에 설치·납품 | **있음** | Neo4j 자체의 소스·라이선스 고지 의무 (수정했다면 수정본 포함) |
| Neo4j를 포함한 제품/어플라이언스 판매 | **있음** | 위와 동일 + 파생저작물 판정 검토 필요 |

> 💡 **AGPL이 아니라 GPL이라는 점이 실무상 결정적으로 유리하다.**
> AGPL이었다면 SaaS 제공만으로도 소스 공개 의무가 발생했을 것이다.

### 3.3 ★ 가장 중요한 쟁점 — "내 애플리케이션이 GPL에 전염되는가"

**답은 연결 방식에 달려 있다.**

| 연결 방식 | GPL 파급 위험 | 판단 근거 |
|---|:---:|---|
| **Bolt 프로토콜 / HTTP API로 접속** (별도 프로세스) | 🟢 **낮음 (권장)** | 애플리케이션과 Neo4j가 **별개 프로그램**이며 네트워크 프로토콜로만 통신한다. 공식 드라이버(Python·Java·JS·Go 등)는 **Apache-2.0** 으로 별도 배포되어 GPL 전염 경로가 아니다 |
| **Java 임베디드 모드** (Neo4j를 라이브러리로 링크) | 🔴 **높음 (금지)** | 같은 JVM 프로세스에서 Neo4j 클래스를 직접 링크 → **파생저작물 판정 가능성이 실재한다.** 애플리케이션 전체에 GPLv3가 파급될 수 있다 |
| **Neo4j 소스를 수정하여 사용** | 🔴 **높음** | 수정본 배포 시 GPLv3로 공개 의무 |
| **사용자 정의 절차(procedure)/함수를 플러그인으로 작성** | 🟡 **검토 필요** | Neo4j 내부 API에 링크되므로 배포 시 법무 검토 권장. 사내 사용만이면 배포가 아니다 |

> 🚨 **본 프로젝트 개발 원칙 — 반드시 준수**
> 1. Neo4j는 **항상 별도 서버 프로세스**로 띄운다. (Docker 컨테이너 권장)
> 2. 애플리케이션은 **Bolt 드라이버(Apache-2.0)** 로만 접속한다.
> 3. **Java 임베디드 모드를 사용하지 않는다.**
> 4. Neo4j 소스를 수정하지 않는다.
> 5. 위 4개를 지키면, 애플리케이션 코드는 **원하는 라이선스로 자유롭게 배포할 수 있다.**

### 3.4 플러그인 라이선스 (별도 확인 필요)

Neo4j 본체와 플러그인의 라이선스는 **다르다.** 본 프로젝트가 사용하는 것들:

| 플러그인 | 용도 | 라이선스 / 조건 |
|---|---|---|
| **neosemantics (n10s)** | RDF/OWL ↔ LPG 이관 (본 프로젝트 핵심) | **Apache-2.0** [공식: `neo4j-labs/neosemantics`] — 제약 없음 🟢 |
| **APOC Core** | 유틸리티 절차 | 라이선스 활성화 키 **불필요** [공식: Operations Manual] 🟢 |
| **Graph Data Science (GDS)** | 그래프 알고리즘 | **라이선스 활성화 키 필요** [공식] — Enterprise 기능. 무료 사용 범위 별도 확인 필요 🟡 |
| **Bolt 드라이버** (Python/Java/JS/Go) | 애플리케이션 접속 | **Apache-2.0** 🟢 |

> ✅ 본 프로젝트가 의존하는 **n10s가 Apache-2.0** 이라는 점은 중요하다 —
> [LPG 선택 근거 §5](lpg-rationale.md)의 하이브리드 아키텍처(OWL → Neo4j 이관)를
> **추가 라이선스 비용 없이** 구현할 수 있다는 뜻이다.

---

## 4. Community vs Enterprise — 기능 제약표

**"무료로 어디까지 가능한가"** 를 판단하는 표다. [공식: Neo4j Operations Manual]

| 기능 | Community | Enterprise | 본 프로젝트 영향 |
|---|:---:|:---:|---|
| 그래프 엔진 · Cypher 질의 | ✅ | ✅ | 핵심 기능은 동일 — 학습·PoC에 충분 |
| 데이터 규모 · 인스턴스 수 제한 | 없음 | 없음 | 제약 아님 |
| **다중 데이터베이스** (system·기본 DB 외) | ❌ | ✅ | 🟡 온톨로지 버전별 분리 운영 시 제약 → 라벨로 우회 가능 |
| **온라인 백업 · 복원** | ❌ | ✅ | 🔴 CE는 **콜드 백업**(`dump`/`load`, 중지 필요)만 → 운영 시 다운타임 발생 |
| **자율 클러스터링 · 페일오버** | ❌ | ✅ | 🔴 CE는 단일 인스턴스 = **SPOF** |
| **역할 기반 접근제어(RBAC)** | ❌ | ✅ | 🔴 사용자별 세분 권한 불가 → 다중 부서 운영 시 치명적 |
| 클러스터 내부 암호화 | ❌ | ✅ | 클러스터 미사용 시 무관 |
| `copy` / 고급 admin 명령 | ❌ | ✅ | 운영 편의 |
| 상용 기술 지원 | ❌ | ✅ | 커뮤니티 포럼만 이용 가능 |

> **해석** — CE의 3대 결핍은 **① 온라인 백업 ② 클러스터링 ③ RBAC** 이다.
> 이 셋이 필요 없는 동안은 CE로 충분하고, 하나라도 필요해지는 순간이 **유료 전환 시점**이다.
> 학습·시연·내부 PoC 단계에서는 셋 다 필요하지 않다 → **현 단계 권고: Community Edition.**

---

## 5. Enterprise Edition을 무료로 쓰는 3가지 합법 경로

Enterprise가 항상 유료인 것은 아니다. Neo4j 공식 법무 페이지는 개발자 대상 제공물을
*"generally provided for free and internal, non-production use"* 라고 명시한다. [공식]

| 경로 | 대상 | 조건 | 본 프로젝트 적용 |
|---|---|---|---|
| **① 개발자 라이선스** | 개발자 개인·팀 | **내부·비운영(non-production)** 사용에 한정. Neo4j Desktop에 포함되어 제공 | ✅ **PoC 단계에 최적** — 클러스터·RBAC까지 무료로 검증 가능 |
| **② 평가(Evaluation) 라이선스** | 도입 검토 조직 | **30일 체험** | ✅ 운영 환경 성능 검증용 |
| **③ 스타트업 프로그램** | 초기 스타트업 | **1년 단위** 무료, 자격 요건 충족 시 만료 전 재신청 가능 (직원 수·투자 단계·매출 기준 등) | 🟡 회사 요건 충족 여부 확인 필요 → §9 |
| **④ 교육(Educational) 라이선스** | 대학 | 교육·학습 목적 | 🟡 대학 협업·교육 과정 운영 시 활용 |
| **⑤ Fair Trade / 공익 프로젝트** | 선별 승인된 공익 프로젝트 | Neo4j 심사 | 해당 시 문의 |

> ⚠️ **비운영(non-production) 경계선에 주의.** 개발자 라이선스로 **실서비스를 운영하면 계약 위반**이다.
> "내부 시연"과 "고객에게 제공되는 서비스"의 경계를 문서로 명확히 정의해 두고 시작할 것.

---

## 6. Neo4j Aura (관리형 클라우드) 요금

인프라 운영 인력을 두지 않는 선택지. 라이선스 대신 **구독료**를 낸다.

### 6.1 요금 체계 [공식, 2026-08 기준]

| 티어 | 가격 | 주요 조건 |
|---|---|---|
| **AuraDB Free** | **$0** | 인스턴스 1개 · **노드 20만 / 관계 40만** 상한 · SLA 없음 · **72시간 미사용 시 자동 일시정지** · 장기 정지 시 삭제 |
| **AuraDB Professional** | **$65 / GB / 월 ~** | 단일 가용영역 · 일일 백업(보존 7일) · 무제한 DB 개수 · 시간 단위 과금 |
| **AuraDB Business Critical** | **$146 / GB / 월 ~** (**최소 2GB**) | **3-가용영역 HA 클러스터 · SLA 99.95%** · RBAC · SSO · 24×7 지원 · 일일 백업(보존 30일) + 시간 단위 PITR · 최대 512GB/DB |
| **AuraDB Virtual Dedicated Cloud (VDC)** | **별도 견적** | 전용 클라우드 · Enterprise Edition 전 기능 · 다중 DB 페더레이션 스케일아웃 |

### 6.2 과금 방식에서 반드시 알아야 할 것

- **시간 단위 과금이다.** 월정액이 아니라 인스턴스가 켜져 있던 시간만큼 GB-시간으로 청구된다.
  → 켜 두면 표시가보다 **훨씬 많이 나온다.** 미사용 인스턴스는 반드시 내릴 것.
- **일시정지(pause) 시 약 20% 요율** 로 낮아진다 [추정/벤더 안내] → **개발용 인스턴스는 야간·주말 정지 운영**이 유효한 절감책.
- **메모리(RAM) 기준 과금**이다. CPU·스토리지는 티어별 비율로 함께 따라온다.
- **Free 티어 상한 표기에 문서 간 불일치가 있다.** FAQ는 20만/40만, 일부 구버전 자료는 5만/17.5만으로 기재.
  → **실제 콘솔에서 확인 필요** (§9).

### 6.3 Aura vs 자체 호스팅 판단표

| 기준 | Aura 유리 | 자체 호스팅(EE) 유리 |
|---|---|---|
| 인프라 운영 인력 | 없음/부족 | 보유 |
| 데이터 소재지 규제 | 지원 리전으로 충족 가능 | **국내 온프레미스 강제 요건** 존재 |
| 초기 비용 | 낮음 (월 단위 시작) | 높음 (연간 계약) |
| 규모 확대 시 | 선형 증가 → 대규모에서 불리해질 수 있음 | 고정비 상각 → 대규모에서 유리 |
| 예측 가능성 | 사용량 변동에 따라 변동 | 연간 고정 |

---

## 7. 자체 호스팅 Enterprise 비용 [추정 — 반드시 견적 확인]

Neo4j는 자체 호스팅 Enterprise의 가격을 **공개하지 않는다** (영업 문의 방식).
아래는 제3자 집계 자료의 추정치이며 **구속력이 없다.**

| 구간 | 규모 예시 | **[추정]** 연간 비용 |
|---|---|---|
| 소~중규모 | 4~8 코어, 표준 지원 | **$20,000 ~ $40,000** |
| 대규모 | 16코어 이상, 프리미엄 지원, 다중 데이터센터 클러스터 | **$80,000 ~ $200,000+** |
| 단가 기준 | 코어당 연간 | **$3,000 ~ $6,000 / core / year** |

**비용을 밀어올리는 요인**

- **클러스터링은 노드마다 라이선스가 필요하다.** 장애 내성 구성은 통상 **최소 3개 프라이머리** →
  라이선스가 3배부터 시작한다. "HA 하겠다"는 결정은 곧 "비용 3배" 결정이다.
- 지원 등급(Standard / Premium)에 따른 차등
- 다중 데이터센터·다중 리전 구성
- 별도 인프라 비용(서버·스토리지·네트워크)과 운영 인건비는 **위 금액에 포함되지 않는다**

---

## 8. 비용 시나리오 3종 — 연간 TCO 추정

> 라이선스/구독료만 계산한 것이며 인프라·인건비는 제외했다. 금액은 **[추정]** 이다.

### 시나리오 A — 학습 · 시연 (현재 단계)

| 항목 | 선택 | 연간 비용 |
|---|---|---|
| DB | AuraDB Free 또는 Community Edition (Docker) | **$0** |
| 플러그인 | n10s (Apache-2.0), APOC Core | **$0** |
| 설계·검증 스택 | rdflib · owlrl · Protégé · Fuseki (오픈소스) | **$0** |
| **합계** | | **$0 (₩0)** |

→ **본 저장소의 현재 범위는 전액 무료로 실행 가능하다.**

### 시나리오 B — 소규모 운영 (내부 서비스, HA 불필요)

| 항목 | 선택 | 연간 비용 |
|---|---|---|
| 운영 DB | AuraDB Professional 8GB, 24×7 가동 | 8GB × $65 × 12 ≈ **$6,240** |
| 개발 DB | AuraDB Professional 2GB, 업무시간만 가동(~30%) | 2GB × $65 × 12 × 0.3 ≈ **$470** |
| **합계** | | **약 $6,700 / 연 (약 900만 원)** |

→ 대안: **Community Edition 자체 호스팅 시 라이선스 $0.** 단 RBAC·온라인 백업·HA를 포기해야 한다.

### 시나리오 C — 본격 운영 (HA · SLA 99.95% 필요)

| 항목 | 선택 | 연간 비용 |
|---|---|---|
| 운영 DB | AuraDB Business Critical 16GB | 16GB × $146 × 12 ≈ **$28,030** |
| 개발/스테이징 | AuraDB Professional 4GB (부분 가동) | ≈ **$940** |
| **합계 (Aura)** | | **약 $29,000 / 연 (약 4,000만 원)** |
| **비교: 자체 호스팅 EE** | 3노드 클러스터 + 표준 지원 | **[추정] $20,000~$40,000 / 연 + 인프라·인건비** |

→ **이 구간에서 Aura와 자체 호스팅의 라이선스 비용이 교차한다.**
   판단 기준은 금액이 아니라 **운영 인력 보유 여부와 데이터 소재지 규제**다.

---

## 9. 확정 전 확인 사항 체크리스트

**Neo4j 영업 문의 항목**

- [ ] 자체 호스팅 Enterprise **정식 견적** (코어 기준 / 인스턴스 기준 / 사용자 기준 중 무엇인가)
- [ ] 클러스터 구성 시 **노드별 라이선스 산정 방식** (프라이머리·세컨더리 각각)
- [ ] 개발/스테이징 환경에 **별도 라이선스가 필요한가**
- [ ] **스타트업 프로그램 자격 요건** (직원 수·설립 연차·투자 단계·매출 상한) 및 당사 해당 여부
- [ ] **한국 리전** Aura 제공 여부 및 리전별 가격 차이
- [ ] 한국어 기술 지원 · 파트너사 제공 여부
- [ ] **GDS(Graph Data Science) 플러그인**의 무료 사용 범위와 별도 과금 여부
- [ ] 연간 선결제 시 할인율, 다년 계약 조건

**Aura 콘솔에서 직접 확인**

- [ ] AuraDB Free의 **실제 노드·관계 상한** (문서 간 불일치 존재 — §6.2)
- [ ] 일시정지 인스턴스의 **실제 청구 요율**
- [ ] Free 인스턴스의 **정지 후 삭제까지 유예 기간** (자료마다 30일/90일로 상이)
- [ ] 스토리지·데이터 전송량 **초과 과금 여부**

**사내 법무 확인**

- [ ] **GPLv3 사내 정책** 상 Community Edition 사용 승인 가능 여부
- [ ] 최종 산출물의 배포 형태 (SaaS / 온프레미스 납품) 확정 → §3.2 의무 판정
- [ ] **개발자 라이선스의 "비운영" 범위**를 사내 문서로 정의
- [ ] 고객사 납품 계약에 서브라이선스 조항이 필요한지

---

## 10. 리스크 및 대응

| 리스크 | 내용 | 대응 |
|---|---|---|
| **라이선스 정책 변경** | Neo4j는 3.5에서 EE를 AGPL→상용으로 전환한 이력이 있다. CE의 GPLv3 유지가 영구 보장되지는 않는다 | 사용 중인 **버전의 라이선스 사본을 보관**. 업그레이드 전 라이선스 변경 여부 확인 |
| **비용 급증** | Aura 시간 과금 특성상 인스턴스 방치 시 예산 초과 | 예산 알림 설정 · 개발 인스턴스 자동 정지 정책 · 월 단위 사용량 리뷰 |
| **벤더 락인** | Neo4j 종속 | **[LPG 선택 근거 §6](lpg-rationale.md)의 락인 방지 원칙** 준수 — 의미의 원천은 벤더 중립 Turtle 파일. GQL 표준 문법 우선 사용 |
| **CE의 SPOF** | 단일 인스턴스 장애 시 서비스 중단 | 정기 `dump` 백업 자동화 · 복구 절차 문서화 · RTO/RPO 목표 명시 |
| **GPL 파급 오류** | 개발자가 임베디드 모드를 쓰면 라이선스 사고 | **§3.3의 4개 원칙을 개발 가이드·코드 리뷰 체크리스트에 명문화** |

### 대안 (참고 — 비용·라이선스 제약이 결정적일 경우)

| 제품 | 라이선스 | 특징 |
|---|---|---|
| **Memgraph** | BSL 1.1 | 인메모리, Cypher 호환 |
| **ArcadeDB** | Apache 2.0 | 완전 개방형, 제약·데이터 상한 없음 |
| **Apache AGE** | Apache 2.0 | PostgreSQL 확장 — 기존 RDBMS 자산 활용 가능 |
| **Amazon Neptune** | 관리형 | LPG·RDF 양쪽 지원, AWS 종속 |
| **DozerDB** | Neo4j CE 기반 | CE에 다중 DB·백업 기능 추가를 표방 — 채택 시 유지보수 지속성 별도 검토 필요 |

> 다만 **[LPG 선택 근거 §4.5](lpg-rationale.md)** 에서 평가한 생태계·인력·도구 성숙도는 Neo4j가 가장 앞선다.
> 대안 검토는 **비용·라이선스가 실제로 결정적 장애가 될 때** 착수한다.

---

## 11. 권고 로드맵

```
[현재] 학습 · 시연
   └─ Community Edition (Docker) 또는 AuraDB Free
      비용 ₩0 · GPLv3 4대 원칙(§3.3) 준수하며 개발 습관 확립
                    │
                    ▼
[3~6개월] PoC · 성능 검증
   └─ Enterprise Edition + 개발자 라이선스 (비운영)
      비용 ₩0 · 클러스터·RBAC 등 유료 기능을 미리 검증
      동시에: 스타트업 프로그램 자격 확인, Neo4j 영업 견적 접수
                    │
                    ▼
[운영 결정 시점] — 판단 기준
   ├─ HA·SLA 불필요 + 인프라 인력 보유 → Community Edition 자체 호스팅 (₩0)
   ├─ 인프라 인력 없음 · 빠른 시작      → AuraDB Professional (~$6,700/연)
   ├─ HA · SLA 99.95% 필요             → AuraDB Business Critical (~$29,000/연)
   └─ 온프레미스 규제 · 데이터 소재지 강제 → Enterprise 자체 호스팅 (견적)
```

**의사결정 트리거** — 아래 중 하나라도 발생하면 유료 전환을 검토한다.

1. 서비스 중단 없이 백업해야 한다 (온라인 백업 필요)
2. 사용자·부서별 데이터 접근 권한을 분리해야 한다 (RBAC 필요)
3. 단일 장애점을 허용할 수 없다 (클러스터링 필요)
4. 벤더의 SLA·기술 지원이 계약 요건이 되었다

---

## 12. 출처

**Neo4j 공식**

- Neo4j Licensing · <https://neo4j.com/licensing/>
- Legal Terms Overview · <https://neo4j.com/legal-terms/>
- FAQ: Neo4j Enterprise Edition Is Moving to an Open Core Licensing Model · <https://neo4j.com/open-core-and-neo4j/>
- Pricing · <https://neo4j.com/pricing/>
- Operations Manual — Introduction (에디션 기능 비교) · <https://neo4j.com/docs/operations-manual/current/introduction/>
- Operations Manual — Configure plugins (플러그인 라이선스 키 요건) · <https://neo4j.com/docs/operations-manual/current/configuration/plugins/>
- Aura Billing Dimensions · <https://neo4j.com/docs/aura/billing/billing-dimensions/>
- AuraDB FAQ · <https://neo4j.com/cloud/platform/aura-graph-database/faq/>
- Aura Free Tier 지원 FAQ · <https://support.neo4j.com/s/article/16094506528787-Support-resources-and-FAQ-for-Aura-Free-Tier>
- GitHub `neo4j/neo4j` (에디션 라이선스 명시) · <https://github.com/neo4j/neo4j>
- GitHub `neo4j-labs/neosemantics` (Apache-2.0) · <https://github.com/neo4j-labs/neosemantics>

**제3자 집계 (추정치 — 구속력 없음)**

- Vendr — Neo4j Software Pricing & Plans 2026 · <https://www.vendr.com/marketplace/neo4j>
- CheckThat.ai — Neo4j Pricing 2026 · <https://checkthat.ai/brands/neo4j/pricing>
- Modern DataTools — Neo4j Pricing (2026) · <https://www.modern-datatools.com/tools/neo4j/pricing>

**라이선스 원문**

- GNU General Public License v3.0 · <https://www.gnu.org/licenses/gpl-3.0.html>
- Apache License 2.0 · <https://www.apache.org/licenses/LICENSE-2.0>

---

*최종 확인: 2026-08-19 · 가격·정책은 변동되므로 계약 전 §9 체크리스트로 재확인할 것.*
