# 품질 요구사항 작성 규칙

기준: ISO/IEC 25010, ISO/IEC 25059, 소프트웨어공학 강의 04장.

품질 요구사항은 **기능 요구사항에 대한 제약**이다. "시스템은 성능이 높아야 한다"는 어떤 동작의 무슨 성능인지 알 수 없어 의미가 없다. 그래서 항상 유스케이스에 붙인다.

## 1. 고르기

유스케이스마다 "얼마나 빨라야, 정확해야, 안전해야, 멈추지 않아야, 바꾸기 쉬워야 하는가"를 묻고 **실패하면 니즈가 깨지는 것만** 고른다. 특성마다 하나씩 채우는 것이 목표가 아니다. 보통 4~8개면 충분하다.

기본 모델은 25010:2023이다. 사용자가 2011판을 쓰면(수업·발주처 양식 등) 그 이름으로 바꾼다.

| 특성 (2023) | 부특성 |
|---|---|
| Functional Suitability 기능 적합성 | Functional completeness, correctness, appropriateness |
| Performance Efficiency 성능 효율성 | Time behavior, Resource utilization, Capacity |
| Compatibility 호환성 | Co-existence, Interoperability |
| Interaction Capability 상호작용 능력 | Appropriateness recognizability, Learnability, Operability, User error protection, User engagement, Inclusivity, User assistance, Self-descriptiveness |
| Reliability 신뢰성 | Faultlessness, Availability, Fault tolerance, Recoverability |
| Security 보안성 | Confidentiality, Integrity, Non-repudiation, Accountability, Authenticity, Resistance |
| Maintainability 유지보수성 | Modularity, Reusability, Analysability, Modifiability, Testability |
| Flexibility 유연성 | Adaptability, Scalability, Installability, Replaceability |
| Safety 안전성 | Operational constraint, Risk identification, Fail safe, Hazard warning, Safe integration |

2011판과 다른 점: Interaction Capability는 Usability, Faultlessness는 Maturity, Flexibility는 Portability였다. Safety·Resistance·Scalability는 2011판에 없다.

**AI 기능이 있으면** 정확도 하나로 끝내지 않는다. 모델은 틀릴 수 있다는 전제로 다음을 검토한다.

| 속성 | 질문 |
|---|---|
| 강건성 Robustness | 처음 보는 입력, 방해, 나쁜 환경에서도 정확도를 유지하는가 |
| 기능 적응성 Functional adaptability | 운영 환경이 바뀌어도 정확도를 유지하는가 |
| 제어 가능성 Controllability | 틀렸을 때 사람이 멈추거나 바로잡을 수 있는가 |
| 설명 용이성 Explainability | 결과의 근거를 보여 주는가 |

## 2. 우선순위

중요도(업무 가치)와 난이도(달성하기 어려운 정도)를 따로 `상/중/하`로 매기고 근거를 쓴다. 돈이 오가는 계산의 정확성처럼 중요하지만 쉬운 것도 있어서 둘을 섞으면 안 된다. 난이도는 직접 제어할 수 없는 외부 요인, 연계 대상 수, 나중에 고치기 어려운 구조인지로 판단한다.

## 3. QA 시나리오 6요소

| 요소 | 쓰는 것 |
|---|---|
| Source of Stimulus | 자극을 일으킨 주체 |
| Stimulus | 시스템에 도착해 응답을 요구하는 조건 |
| Artifact | 자극을 받고 **응답을 수행하는** 대상 |
| Environment | 자극이 일어나는 상황. 정상, 최대 부하, 저하 운용 등. 부하는 수치로 |
| Response | 시스템이 하는 동작. 판단·감지 동작까지 |
| Response Measure | 응답을 재는 값. 시작·끝 시점, 통계량(평균, 95퍼센타일), 한계값 |

특성별로 채우는 요령

| 특성 | Source / Stimulus | Environment | Measure |
|---|---|---|---|
| 성능 | 외부 엔티티 / 주기적·산발적 요청과 그 양 | 정상, 최대 부하, 과부하 | 지연, 처리율, 미처리율, 지터, 자원 사용률 |
| 가용성 | 고장 난 부분 / crash, 누락, 잘못된 타이밍·응답 | 정상, 저하 운용 | 가용성 %, 탐지 시간, 복구 시간 |
| 변경용이성 | 개발자·운영자 / 기능·플랫폼·규격 변경 요청 | 개발, 배포, 실행 시점 | 영향받는 범위, 공수, 적용 시간 |
| 사용성 | 최종 사용자 / 배우기, 효율적 사용, 실수 줄이기 | 실행 시점 | 작업 시간, 조작 횟수, 오류율, 성공률 |
| 시험용이성 | 테스터 / 시험 수행 | 시험 환경 | 시험 설계·실행 공수 |
| 보안 | 공격자 / 무단 접근·변조·가용성 저하 시도 | 온라인, 내부망 등 | 탐지 시간·정확도, 막아 낸 비율, 복구 시간 |

## 4. 자주 하는 실수

- Description이 길다. 2~3줄로 핵심만 쓰고 나머지는 6요소에 둔다.
- Stimulus가 3장 인터페이스 항목이나 유스케이스의 입력과 이름이 다르다. 같은 것을 가리키면 이름도 같아야 한다.
- Measure가 Response를 재지 않는다. Response가 "알림을 전송한다"면 끝 시점도 전송 완료다. 화면 표시까지 재려면 Response부터 고친다.
- 사람이나 외부 업체의 일을 Response·Measure에 넣는다. "담당자가 1시간 안에 조치한다"는 시스템 요구사항이 아니다.
- 시스템이 복구하지 못하는데 가용성 %를 약속한다. 할 수 있는 것이 탐지와 통보면 탐지·통보 시간을 잰다.
- 가용성 %만 쓴다. 허용 중단 시간으로 바꿔 현실적인지 본다. 99%는 연 약 3.65일, 99.9%는 약 8시간 45분, 99.99%는 약 52분이다.
- "유지보수가 쉬워야 한다"처럼 무엇을 바꿀 때인지가 없다. 구체적인 변경 하나를 고른다.
- 설계 수단(캐시, 이중화, ping)을 Response에 쓴다. 관찰되는 결과로 바꾼다.
