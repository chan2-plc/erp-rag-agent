# KOCO PP Configuration 기록

시스템: 교육용 SAP S/4HANA 서버 (Fiori 런치패드에서 트랜잭션 실행) · 플랜트 IC05 KOCO Incheon Plant
스크린샷: `스크린샷/조직구조/`

## Step 1. 플랜트 MRP 파라미터 (Ch.06 2.1, OPPQ)

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 1-1 | Maintain → Plant IC05 | IC05 KOCO Incheon Plant 조회됨 | 스크린샷 2026-10-29 17.17.48.png |
| 1-2 | Maintain Plant Parameters 화면 | Planning Run 항목 전부 Maintained → IC05 파라미터가 이미 있음(플랜트 생성 때 복사된 것으로 보임). Create/Copy 불필요 | 스크린샷 2026-10-29 17.19.16.png |
| 1-3 | Number Ranges → Planned Orders | 구간 01 (Simulative planned orders 01) | 스크린샷 2026-10-29 17.22.17.png |
| 1-4 | Number Ranges → Purchase Requisitions | 구간 01 | 스크린샷 2026-10-29 17.22.31.png |
| 1-5 | Number Ranges → MRP Lists | 구간 01 | 스크린샷 2026-10-29 17.22.38.png |
| 1-6 | MRP Controllers → New Entries (목록 비어 있었음) | M05 "KOCO MRP Planner" 입력 → Data was saved | 스크린샷 2026-10-29 17.26.57.png · 17.27.14.png · 17.30.57.png |
| 1-7 | MRP Controllers 목록 | IC05 / M05 / KOCO MRP Planner | 스크린샷 2026-10-29 17.31.24.png |
| 1-8 | Floats → New Entries | 키 001: Op.Per. 1 · Fl.Bef. 0(빈칸) · Fl.After 0(빈칸) · Rel.Per. 1 → Data was saved | 스크린샷 2026-10-29 17.33.21.png |

Floats 값 근거: Ch.06은 1/1/1/1. KOCO는 생산 전·후 여유를 0으로 둠. 벌크 2일·완제품 3일 기준으로 D 일정(여유 1일)을 짰기 때문에, 앞뒤 여유를 1일씩 넣으면 리드타임 스케줄링에서 생산에 쓸 날이 남지 않음.

## Step 2. 생산 스케줄링 프로파일·생산 스케줄러 (Ch.06 2.2~2.3)

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 2-1 | OPKP 기존 목록 (다른 팀: AB00·BD01·DL00·DL92·HD00 = 10, P100·P102 = ZP01, P103 = ZP03) | IC05 없음 확인 | 스크린샷 2026-10-29 17.38.22.png |
| 2-2 | OPKP New Entries → IC05 / 10 "KOCO Release & Schedule" (On Creation: Release ☑ · On Release: Schedule Order ☑) | 입력 화면 위·아래 | 스크린샷 2026-10-29 17.39.04.png · 17.41.56.png |
| 2-3 | OPKP 목록 | IC05 / 10 / KOCO Release & Schedule 저장됨 | 스크린샷 2026-10-29 17.42.14.png |
| 2-4 | OPJ9 기존 목록 | IC05 없음 확인 | 스크린샷 2026-10-29 17.49.57.png |
| 2-5 | OPJ9 New Entries → IC05 / S05 "KOCO Prod Scheduler" / 프로파일 10 | Data was saved | 스크린샷 2026-10-29 17.51.14.png |
| 2-6 | OPJ9 목록 | IC05 / S05 / KOCO Prod Scheduler / 10 | 스크린샷 2026-10-29 17.51.37.png |

OPKP 10에서 기본값 그대로 둔 칸: Confirm Available Partial Qty(부분 확정 안 함) · Automatic Goods Receipt(벌크는 품질검사 재고·배치번호 입력 때문에 MIGO 수동 입고) · Batch Management 빈칸(= 오더에서 배치 자동 생성 안 함, 입고 때 직접 입력) · WM Request 빈칸.

## Step 3. 오더유형 ZBLK·ZFIN (OPJH, 클라이언트 공용)

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 3-1 | OPJH 목록 확인(보기만) | PP01·PP02·PP04·PPC1·PPK1·PPME 6개뿐, Z 오더유형 없음 → ZBLK·ZFIN 겹침 없음. 번호범위 칸 PP01 = 01(내부), PP02 = 02(외부 번호) | (채팅에 붙여 줌 17:54) |
| 3-2 | PP01 선택 → Copy As (F6) | | 스크린샷 2026-10-29 17.55.20.png |
| 3-3 | 복사본 상세: ZBLK "KOCO Bulk Production Order" | Order category 10 · CO Partner Update Semi-active · Residence Time 1/1 · **Settlement Profile PP01** · 상태 프로파일 없음 (PP01 값 그대로) | 스크린샷 2026-10-29 17.56.06.png |
| 3-4 | ZFIN "KOCO Finished Goods Order" 복사·저장 | Data was saved · 번호범위 01 | 스크린샷 2026-10-29 17.57.36.png |
| 3-5 | OPJH 목록(Display) | 8개 = PP01·PP02·PP04·PPC1·PPK1·PPME·**ZBLK·ZFIN**, 둘 다 번호범위 01 | 스크린샷 2026-10-29 17.59.01.png |

관련 항목을 복사하지 않는 이유: 같이 복사하면 PP01 설정이 있는 다른 팀 플랜트(DL00·P100 등)마다 ZBLK·ZFIN 행이 생길 수 있음. IC05용 오더유형별 파라미터는 Step 4(OPL8)에서 직접 만듦.

## Step 4. 오더유형별 파라미터 IC05 × ZBLK·ZFIN (OPL8, Ch.06 2.5)

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 4-1 | OPL8 목록 확인 | IC05 행 없음. 다른 플랜트(AB00·BD01·DL00·DL92·HD00·P102)에도 ZBLK·ZFIN 행 없음 → Step 3에서 관련 항목이 복사되지 않음 = 다른 팀 설정에 영향 없음 | 스크린샷 2026-10-29 18.06.41.png |
| 4-2 | DL00/PP01 Copy As → Plant IC05 · Order Type ZBLK | ❌ 오류 "Entry PP01 does not exist in TCK03 (check entry)" (Cost Accounting 탭, Planned Costs 칸) | 스크린샷 2026-10-29 18.08.50.png |
| 4-3 | Planned Costs 칸 F4 | IC05에서 고를 수 있는 원가계산 변형 7개 = PPP1 Production Order: Planned · PPP2 Production Order: Actual · PPP3 Product Cost Collector · PS02/PS03 Network · Z421/Z422 KLIFE(다른 팀). **GBI의 PP01·PP04는 목록에 없음** | 스크린샷 2026-10-29 18.11.32.png · 18.11.53.png |
| 4-4 | Planning 탭 확인 | BOM Application PP01 (Production - General) · Reservation/PR 3 · Reduction Strategy 01 · Batch Search Procedure 빈칸 · Inspection Type 빈칸 | 스크린샷 2026-10-29 18.12.12.png |
| 4-5 | Implementation 탭 확인 | 전부 해제 · MES Integration Inactive (DL00 값 그대로) | 스크린샷 2026-10-29 18.12.22.png |
| 4-6 | ZBLK 복사 화면: Planning 탭(Production Version 0 자동 선택 · Routing P · Reduction Strategy 01 = DL00 값) · Cost Accounting 탭(**PPP1 / PPP2** · Planned Cost Calcul. 2 저장할 때 계획원가 계산 · Default Rule **PP1**) | ZBLK 저장됨. 단 Reduction Strategy 01도 같이 저장됨 | 스크린샷 2026-10-29 18.24.06.png · 18.24.13.png |
| 4-7 | IC05/ZBLK Copy As → ZFIN | ❌ 오류 "Entry IC05 01 does not exist in T499Q (check entry)" = IC05에 감축 전략 01이 정의돼 있지 않음 | (채팅에 붙여 줌 18:28) |
| 4-8 | 해결: ZBLK·ZFIN 둘 다 Reduction Strategy 빈칸으로 바꿔서 저장. ZFIN 원가 탭 PPP1/PPP2/PP1 | 저장됨 | 스크린샷 2026-10-29 18.28.07.png (채팅 18:29 = ZBLK에 01이 남아 있던 화면) |
| 4-8a | 확인: ZBLK·ZFIN Planning 탭 Reduction Strategy 빈칸 | ✅ | 스크린샷 2026-10-29 18.33.05.png · 18.33.18.png |
| 4-9 | OPL8 목록 | **IC05/ZBLK KOCO Bulk Production Order · IC05/ZFIN KOCO Finished Goods Order** 두 줄. 다른 플랜트 행 변화 없음 | 스크린샷 2026-10-29 18.30.55.png |

Reduction Strategy 빈칸 이유(KOCO 기준): 감축 전략은 일정이 기간에 안 들어갈 때 여유일을 줄이고 작업을 겹치거나 나눠서 자동으로 압축하는 규칙. KOCO는 여유일을 이미 0으로 뒀고, 숙성·세척 시간은 실제로 줄일 수 없음 → 압축하지 않고 일정 초과를 경고로 보여서 사람이 판단(12월 충진 부하 조정 장면과 같은 원칙).
교훈: 복사해 온 값은 저장할 때 검사를 안 거치고 들어갈 수 있음(ZBLK는 01이 그대로 저장됐고, ZFIN을 복사할 때 비로소 오류가 남) → 복사한 뒤 칸마다 직접 확인.

**트러블슈팅 기록(보고서·자소서 소재)**: GBI 기준 플랜트 DL00의 설정 행을 복사했더니, 그 안의 원가계산 변형 PP01/PP04가 IC05에서는 유효하지 않아 검사 오류(TCK03)가 남. F4로 IC05에서 쓸 수 있는 값을 확인해 보니 SAP S/4HANA 표준 생산오더용 PPP1(계획)·PPP2(실제)가 있었음. KOCO 원가 구조(계획원가 대비 실제원가 차이를 CO가 분석)에 맞는 표준값이라 이것을 선택함. 다른 팀이 만든 Z421·Z422(KLIFE)는 쓰지 않음.

원칙: Ch.06은 설정 순서·점검 목록으로만 쓰고, 값은 KOCO 설계 기준으로 정함. DL00을 복사한 칸도 KOCO에 맞는지 하나씩 확인.
**CO 담당에게 알릴 것**: KOCO 생산오더 원가계산 변형 = **PPP1(계획)·PPP2(실제)**(교재의 PP01/PP04 아님) · 정산 프로파일 PP01 · 기본 정산 규칙 PP1(Production Mat. Full settlement = 자재로 전액 정산) · Results Analysis Key 빈칸(재공품 계산 안 함) · 차이키는 OPL8에 칸이 없음 → 자재 마스터 Costing 1 뷰 또는 플랜트 기본값(OKVW)에서 000001.

## Step 4-2. 가용성 체크 제어 IC05 × ZBLK·ZFIN (OPJK, Ch.06 2.9)

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 4-10 | OPJK 목록에서 DL00/PP01 1·2 선택 → Copy As | | 스크린샷 2026-10-29 20.15.33.png |
| 4-11 | 1번(생성 때) → IC05/ZBLK. 자재 No check ☑ · PP · 능력 No check ☑ | PRT 체크 규칙에 복사돼 온 `PP`가 PRT용 규칙(01·02)이 아님 → **PRT No check ☑ + 규칙 빈칸**으로 수정 | 스크린샷 2026-10-29 20.17.54.png (수정 전) |
| 4-12 | 2번(릴리스 때) → IC05/ZBLK. 자재 No check ☐ · PP · PRT No check ☑ · 능력 No check ☑ | 복사 값 Release material = 1(부족하면 사용자가 판단) → **2(부족하면 릴리스 안 함)**으로 바꿈 | 스크린샷 2026-10-29 20.20.41.png (수정 전) |
| 4-12a | 2번 Release material 1 → 2 입력 | Copy → 저장. ⚠️ **2는 "Release permitted despite missing parts"(부족해도 릴리스 허용)였음 = 잘못된 값**(Claude가 2 = 부족하면 릴리스 안 함으로 잘못 안내). 21:08 상세 화면에서 발견 → 4-22에서 수정 | 스크린샷 2026-10-29 20.24.53.png |
| 4-13 | IC05/ZBLK 1·2 Copy As → ZFIN 1·2 | OPJK 목록에 **IC05 ZBLK 1·2 · ZFIN 1·2** 4줄 | 스크린샷 2026-10-29 20.26.33.png |

| 4-14 | 검사 범위 확인(보기만, 클라이언트 공용): Configure Scope of Availability Check → 02 Individ. Requirement + PP | ⚠️ **With Quality Inspection Stock ☑** (품질검사 재고를 가용 재고로 셈) · Safety Stock ☑ · Stock in Transfer ☑ · Blocked ☐ · Restricted ☐ · PR ☑ · PO 포함 · 수요(판매·납품·예약·종속소요) ☑ | 스크린샷 2026-10-29 20.37.09.png |

⚠️ **발견**: 공용 PP 체크 규칙은 품질검사 재고를 가용 재고로 셈 → 검사 중인 벌크가 있어도 ZFIN 릴리스가 통과함 → OPJK만으로는 A5(검사대기 벌크 충진 금지)를 릴리스 단계에서 못 막음. 공용 표라 수정 금지. 대안 = (1) KOCO 전용 체크 규칙을 새로 만들어 품질검사 재고 제외 후 OPJK IC05 행에만 연결 / (2) 설정 추가 없이 출고(261) 단계에서 막힘(품질검사 재고에서는 출고 불가)에 의존 → 팀 결정 필요.

### Step 4-2a. KOCO 전용 체크 규칙 K5 (A5 결정 ①, 10/29 사용자 선택)

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 4-15 | Define Checking Rule → New Entries **K5 "KOCO PP check (no QI stock)"** | Data was saved | 스크린샷 2026-10-29 20.40.36.png |
| 4-16 | 체크 규칙 목록(27개): 01·02·03·A·AE·AQ·AR·AV·AW·B·BE·BO·BQ·BV·BW·D1~D5(설명 없음, 다른 팀 것으로 보임)·**K5**·PM·PP·PS·RP·RS·SM | K5 겹침 없음 | 스크린샷 2026-10-29 20.41.44.png |
| 4-17 | 검사 범위: 02+PP Copy As → **02+K5**. 품질검사 재고 ☐ · 구매요청 ☐ · 구매오더·계획오더·생산오더 Exclude · 안전재고·이동 중 재고 ☑ · 수요(판매·납품·예약·종속소요) ☑ · **Result After Check Horizon: Full → Z Zero Confirmation** | Copy 전 화면 | 스크린샷 2026-10-29 20.46.05.png (20.43.59는 폴더에서 빠짐) |
| 4-18 | Enter | ⚠️ 경고 "If secondary requirements are included, include order requirements also." = 종속소요(계획오더 부품 소요)는 세면서 종속 예약(생산오더 부품 예약)은 Exclude라 앞뒤가 안 맞음 | 스크린샷 2026-10-29 20.46.23.png |
| 4-19 | With Dependent Reservations 선택지 = Exclude / A Withdrawable Only / X All → **A** 선택 | | 스크린샷 2026-10-29 20.51.29.png |
| 4-20 | Enter | ❌ 오류 "aATP is inactive for checking group 02; zero confirmation not supported" = Zero Confirmation은 고급 ATP(aATP)가 켜진 체크 그룹에서만 쓸 수 있음. aATP 설정은 클라이언트 공용(SD 포함 전 팀 영향)이라 건드리지 않음 | 스크린샷 2026-10-29 20.52.53.png |
| 4-21 | 해결: Result After Check Horizon → Full Confirmation으로 되돌리고 Copy → 02/K5 목록에 생김 → Save | ✅ Data was saved (02/K5 KOCO PP check (no QI stock)) | 스크린샷 2026-10-29 20.56.44.png · 21.01.46.png |
| 4-22 | OPJK IC05/ZBLK/2: Checking Rule PP → **K5**, Release material 2 → **3** 입력 | 저장(다음 화면에 Data was saved). Enter 전 화면이라 설명 문구는 옛 문구 | 스크린샷 2026-10-29 21.10.53.png |
| 4-22a | 재확인: IC05/ZBLK/2 = **K5 "KOCO PP check (no QI stock)" · Release material 3 "No release if parts are missing"** | ✅ | 스크린샷 2026-10-29 21.17.40.png |
| 4-23 | OPJK IC05/ZFIN/2: 수정 전(PP / 2) → **K5 "KOCO PP check (no QI stock)" · Release material 3 "No release if parts are missing"** | ✅ | 스크린샷 2026-10-29 21.11.05.png (수정 전) · 21.12.08.png (수정 후) |

Release material 코드(이 시스템 기준, 화면 설명으로 확인): 1 = User decides on release if parts are missing · 2 = Release permitted despite missing parts · **3 = No release if parts are missing (KOCO)**.
교훈: 코드 숫자를 짐작하지 말고 F4 목록이나 Enter 뒤 설명 문구로 확인.

종속 예약 A 근거: 릴리스된(출고 가능한) 오더 예약만 셈 → 이미 시작한 오더 몫은 지키고, 대기(CRTD) 오더끼리는 사람이 릴리스 순서를 정함("순서는 사람이 판단" 원칙). X(All)이면 날짜가 빠른 대기 오더가 벌크를 선점해 사람이 D를 먼저 돌리려 해도 막힘.
**알려진 한계(K5 + Full Confirmation)**: 시작일이 보충 리드타임(벌크 = 생산 2일 + 검사 3일 = 5일)보다 멀면 재고가 없어도 확정됨. 보완: ①계획오더 전환은 오픈일(시작 1일 전) 무렵에 함 → 그때는 리드타임 안이라 검사 합격 재고만 셈 ②그래도 품질검사 재고에서는 생산 출고(261)가 불가능 → 출고 단계에서 한 번 더 막힘. (선택) 더 엄격하게 하려면 SF001~003 자재 MRP 3의 Total Replenishment Lead Time을 길게 잡는 방법이 있음 → 팀 판단.

Check Horizon 값 근거: Full Confirmation = 보충 리드타임이 끝나는 날에 "그때는 무조건 조달된다"고 가정해 전량 확정(예전 'RLT 포함 체크'). Zero Confirmation = 그런 가정을 하지 않음(예전 'Check without RLT'). 오더를 만드는 순간 릴리스 검사가 도는 KOCO에서 Full로 두면 시작일이 5일(벌크 생산 2 + 검사 3) 넘게 남은 충진 오더는 벌크가 없어도 통과 → Z 선택.
종속 예약 포함 근거: 다른 생산오더가 이미 잡아 둔 벌크·원료를 빼고 계산해야 같은 벌크를 두 오더에 동시에 약속하지 않음(12월 A·B·C·D 주문이 한 주에 몰리는 장면).

K5 = **실제로 창고에 있고 검사에 합격한 재고만** 셈. 입고 예정을 빼는 이유: OPKP가 생성하면 바로 릴리스 → 릴리스 검사가 오더를 만드는 순간 돌아감 → 입고 예정을 세면 아직 만들지도 않은 벌크로 충진 오더가 릴리스됨.

KOCO 기준 이유: 생성 때 검사 안 함(OPKP가 생성하면 바로 릴리스 → 릴리스 검사가 곧바로 돌아감). 릴리스 때 자재 검사 + 부족하면 릴리스 안 함 → 품질검사 재고에 있는 벌크는 가용 재고로 안 잡혀 충진 오더(ZFIN)가 CRTD로 남음 = **A5 시연 장면**. 능력은 자동으로 막지 않고 부하 화면을 보고 사람이 조정. PRT는 KOCO 라우팅에 없음. Batch assignment Release material 빈칸(벌크 배치는 출고할 때 MIGO에서 직접 입력하므로 릴리스 때 배치가 지정돼 있지 않아도 됨).

✅ **(21:26 처리)** OPKP IC05/10 Order Type 칸 = **Make-to-Stock ZBLK · Make-to-Order ZFIN** 입력(ETO·Without Material 빈칸) → 스크린샷 2026-10-29 21.26.14.png. 저장 메시지 캡처는 아직 없음.
(원래 메모) **나중에 돌아올 것**: OPKP 10의 **Order Type 칸**(Make-to-Stock / Make-to-Order). 지금 넣으면 아직 없는 오더유형이라 오류가 남 → Step 3(ZBLK·ZFIN 생성)·Step 4(OPL8 IC05 배정) 뒤에 **Make-to-Stock = ZBLK**(벌크 SF001~003, collective) · **Make-to-Order = ZFIN**(완제품, 전략 50/20)으로 입력.

메모
- 번호범위는 클라이언트 공용이라 보기만 함(변경 없음). 구간 01을 다른 팀과 같이 쓰므로 계획오더·PR 번호가 1부터 시작하지 않고 다른 팀 번호 사이에 섞여 나올 수 있음.
- 상태 "To maint."는 미설정이라는 뜻이 아님. 별도 화면에서 관리하는 항목이라는 표시(번호범위가 01로 배정돼 있는데도 To maint.로 나옴).

## Step 5. 생산오더 스케줄링 파라미터 (OPU3, Ch.06 2.10)
경로: SPRO → Production → Shop Floor Control → Operations → Scheduling → Define Scheduling Parameters for Production Orders

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 5-1 | 목록 확인: IC05 행 없음. 다른 플랜트는 Plant/Order type/PrSup = `*`(모든 스케줄러) + `000` 행 | | (채팅 21:28) |
| 5-2 | DL00/PP01/`*` Copy As → **IC05/ZBLK/`*`** | 기본값: Generate Capacity Reqs ☑ · Adjust Dates "Adjust basic dates, adjust dep. reqmts to operation date" · 2 Backwards · Automatic Scheduling ☑ · Operation Segment Setup · Reduction type All operations · Max reduction level 6 | (채팅 21:30) |
| 5-3 | 변경: **Start in the Past 90** · **Maximum reduction level 0 Do not reduce** | ✅ IC05/ZBLK/* 상세(KOCO 이름으로 표시) | 스크린샷 2026-10-29 21.31.15.png (드롭다운) · 21.35.14.png (변경 후) |
| 5-4 | IC05/ZBLK/* Copy As → IC05/ZFIN/* | ✅ 목록에 IC05 ZBLK * · ZFIN * 두 줄 | 스크린샷 2026-10-29 21.36.04.png |

KOCO 기준 이유: PrSup `*` = 자재에 S05가 빠져도 적용됨. Start in the Past 90 = 운영 구간 10~12월을 다 덮어 시연 때 과거 날짜 장면을 만들어도 오늘부터 다시 계산되지 않음(잠정, 시연 날짜 팀 결정 후 조정). 감축 0 = 감축 전략 빈칸·Floats 0과 맞춤, 일정 초과는 사람이 판단. Generate Capacity Reqs ☑ = 12월 충진 부하가 능력 화면에 보이게.

## Step 6. 남은 기본설정 정리 (11/02) — Ch.06 1.1 · 2.11 · 2.17

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 6-1 | 1.1 Location: SPRO → Enterprise Structure → Definition → Logistics - General → Define Location → New Entries **IC05 / INCHEON / KOCO Incheon Plant** (주소 Country KR) | ✅ Data was saved | 스크린샷 2026-11-02 20.34.26.png |
| 6-2 | 2.11 확인 파라미터: SPRO → Production → Shop Floor Control → Operations → Confirmation → Define Confirmation Parameters → New Entries IC05/ZBLK → Individual Entry General 탭: **Confirmation Type X Final confirmation · Clear Open Reservations ☑** (나머지 New Entries 기본값) | ✅ Data was saved | 스크린샷 2026-11-02 20.37.58.png |
| 6-3 | 같은 값으로 IC05/ZFIN → 목록에 **IC05 ZBLK·ZFIN** 두 줄 (다른 플랜트 행 변화 없음) | ✅ | 스크린샷 2026-11-02 20.38.36.png |
| 6-4 | 2.17 입고 평가: SPRO → Production → Shop Floor Control → Integration → Define Valuation of Goods Received → New Entries IC05 | ⚠️ **001 Planned Valuation: Mat.**로 저장됨 (다른 플랜트 AB00·BD01·DL00·HD00은 007 Production Order: Actual) | 스크린샷 2026-11-02 20.45.17.png · 20.45.26.png |
| 6-4a | 목록에서 IC05 Va. 칸 001 → **007** 수정 | ✅ IC05 / 007 Production Order: Actual | 스크린샷 2026-11-02 20.47.58.png |

교훈(10/29 Release material과 같은 종류): 드롭다운·F4에서 고른 코드는 저장 후 목록에서 설명 문구까지 다시 확인.

New Entries로 만든 이유: OPL8 때처럼 다른 플랜트 행을 복사하면 IC05에서 안 맞는 값이 같이 딸려 올 수 있음. 이 화면에서 KOCO가 정할 값은 두 칸뿐이라 새로 만듦.
KOCO 기준 이유
- Location: KOCO는 인천 공장 1곳. 작업장 Basic Data의 Location 칸에 연결.
- Final confirmation: 오더 1건 = 배치 1개를 끝까지 만들고 실적을 한 번 입력하는 것이 기본(여러 날 걸리는 D 충진은 확인 화면에서 부분 확인으로 바꿀 수 있음).
- Clear Open Reservations ☑: 원료·벌크를 MIGO로 직접 출고하면 실제 투입량이 계획(예: SF003 1,020kg)과 다를 수 있음 → 최종 확인 때 남은 예약을 정리해야 MRP가 이미 끝난 오더의 소요를 계속 잡지 않음. Backflush 여부와 무관(Backflush는 자재·작업장·라우팅에서 정함).
- 입고 평가 007 Production Order: Actual: 이동평균가(V) 자재를 생산오더로 입고할 때 쓰는 값. KOCO가 생산하는 SF·FG는 전부 표준가(S)라 입고는 항상 표준가 → 실제 영향 없음, 플랜트 행만 채워 둠.

## Step 7. 마스터 데이터 준비 — 작업장 담당자 (Ch.06 3.8, 11/02)
스크린샷: `스크린샷/마스터 코드/`

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 7-1 | SPRO → Production → Basic Data → Work Center → General Data → Determine Person Responsible → New Entries **IC05 / W05 / KOCO PP Engineer** | ✅ Data was saved | 스크린샷 2026-11-02 21.02.52.png |
| 7-2 | 목록 확인: 다른 플랜트는 000(GBI)·001~004(다른 팀) → IC05 W05 한 줄 추가, 겹침 없음 | ✅ | 스크린샷 2026-11-02 21.03.02.png |

W05 이유: 작업장 Basic Data의 필수 칸. 키는 플랜트별이라 다른 팀과 충돌 없음. M05(MRP)·S05(스케줄러)와 같은 규칙으로 W(Work center).
3.7 공유 능력(SHIFT)은 만들지 않음: 공유 능력은 여러 작업장이 같은 설비·인원을 나눠 쓸 때 쓰는 것. KOCO는 작업장마다 설비(배합기·충진기)·인원이 따로라 각 작업장 안에서 능력을 직접 입력.

## Step 8. 작업장 4개 (Ch.06 3.9, 11/04) — 확정 표 = `작업장_설계_검토.md` (b)
경로: SAP 메뉴(SAP Easy Access, IMG 아님) → Logistics → Production → Master Data → Work Centers → Work Center → Create (CR01)

### 8-1. WC_MIX05 KOCO Mixing(Bulk)
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 8-1-1 | 첫 화면: IC05 / WC_MIX05 / 범주 0001 Machine · Copy from 비움 | | 스크린샷 2026-11-04 13.30.07.png |
| 8-1-2 | Basic Data: 담당자 W05 · Location INCHEON · Usage 009 All task list types · Backflush ☐ · 표준값 키 SAP1 Normal production → Setup·Machine·Labor 순서 확인, 세 줄 모두 no checking | ✅ | 스크린샷 2026-11-04 13.31.21.png |
| 8-1-3 | Default Values: Control key PP01 · 단위 Setup MIN · Machine MIN · Labor 빈칸 | ✅ | 스크린샷 2026-11-04 13.32.37.png |
| 8-1-4 | Capacities 수식 F4 목록(36개) 확인: 능력소요 SAP005 Setup rqmts·SAP006 Machine rqmts·SAP007 Labor rqmts / 스케줄링·원가 SAP001 Setup time·SAP002 Machine time·SAP003 Labor time (SAPR·SAPFL·SAPC = 반복·연속·공정산업용, 안 씀) | | 스크린샷 2026-11-04 13.40.31.png · 13.40.40.png · 13.40.54.png |
| 8-1-5 | 능력 상세: 001 "KOCO Mixer 1 shift" · Capacity Responsible **A Planner group A**(CP1~CP4는 다른 사람 이름이라 제외) · Factory Calendar 빈칸(플랜트 달력 사용, 오류 없음) · H · 08:00~17:00 · 휴식 1h · 85% · 1개 · 유한 스케줄링 ☑ · 여러 공정 동시 사용 ☐ · Overload 빈칸(=0) | ✅ **Operating time 6.80 · Capacity 6.80 H = 하루 408분** | 스크린샷 2026-11-04 13.44.06.png(입력) · 13.46.18.png(계산 후) |
| 8-1-6 | Capacities 첫 화면: 001 Machine · Setup Formula **SAP005** · Processing Formula **SAP006** · Teardown·Other 빈칸 | ✅ | 스크린샷 2026-11-04 13.47.14.png |
| 8-1-7 | Scheduling: Capacity category 001 · Setup SAP001 · Processing SAP002 · Teardown·Int. Proc.·Queue time·Work dimension 빈칸 | | 스크린샷 2026-11-04 13.47.26.png (입력 전 화면) |
| 8-1-8 | Save (Costing 탭 빈칸) | ✅ "Work center WC_MIX05 in plant IC05 was created" | 스크린샷 2026-11-04 13.48.29.png |

KOCO 기준 이유: 배합은 설비(배합기 1대)가 속도를 정함 → 기계 범주·비례 시간 = Machine 칸. Queue time 빈칸 = 숙성 1일은 작업장이 아니라 라우팅에서 넣음(작업장에 넣으면 이 작업장의 모든 공정에 붙음). 능력 수식(SAP005/006)을 스케줄링 수식(SAP001/002)과 따로 넣어야 CM01 부하가 잡힘(Codex 검토 지적 2).
원가 탭: CO 담당 코스트센터 KRMX10·활동유형 MIXH05 생성 후 Change(CR02)로 Setup = MIXH05/SAP001, Machine = MIXH05/SAP002.

### 8-2. WC_FIL05 KOCO Filling (FG) — WC_MIX05 복사
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 8-2-1 | 1차 시도: Copy from IC05/WC_MIX05 → 설명·능력 이름이 서로 바뀌어 들어감(수정) → Costing 탭이 열려 **"Make an entry in mandatory field Cost Center"** (원가 연결 시작일 11/03/2026 자동, 관리회계영역 KR05) → Cost Center F4에 **KRPK10 없음**(CO 담당 CC 미생성) → 저장 불가 → **Cancel** | ❌ 저장 안 함 | 스크린샷 2026-11-04 14.05.46.png · 14.06.17.png · 14.06.32.png · 14.10.25.png · 14.10.50.png |
| 8-2-2 | 2차: Copy from 창 Display All Screens ☑ · Basic Data·Default Values·Capacities·Scheduling ☑ · **Texts·Costing·Technology ☐** → 설명 **KOCO Filling (FG)** · 능력 001 **KOCO Filler 1 shift**(능력 상세 위쪽 WC_FIL05·Pooled ☐ = 충진 전용 능력 새로 생성) · Costing 탭 안 누름 | 노란 경고 "Not all screens were displayed from the object to be copied" → 탭·버튼 다 열어 본 뒤 Save | 스크린샷 2026-11-04 14.24.22.png (Scheduling 001·SAP001·SAP002) |
| 8-2-3 | Save | ✅ "Work center WC_FIL05 in plant IC05 was created" | 스크린샷 2026-11-04 14.27.03.png |

교훈: 작업장 Costing 탭은 **열기만 해도 원가 연결 데이터가 시작돼 Cost Center가 필수**가 됨 → 코스트센터가 생기기 전에는 Costing 탭을 누르지 않음(복사할 때도 Costing ☐).
FIL 원가 탭(나중): KRPK10 / FILH05 — Setup SAP001 · Machine SAP002. 원가 연결 시작일은 10/01/2026 이전으로(운영 구간 10월부터).

### 8-3. WC_PAC05 KOCO Packing (Label/Carton) — 새로 생성(사람 작업장)
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 8-3-1 | 첫 화면 IC05 / WC_PAC05 / 범주 F4 설명 **Labor = 0003**(이 시스템 번호, 교재 번호와 다름) · Copy from 비움 → Basic Data: 설명 KOCO Packing (Label/Carton) · W05 · INCHEON · 009 · Backflush ☐ · Advanced Planning ☐ · SAP1 · 세 줄 no checking | ✅ | 스크린샷 2026-11-04 14.32.39.png |
| 8-3-2 | Default Values: PP01 · Setup MIN · **Machine 빈칸 · Labor MIN** / Capacities: 능력 범주 **002 Person** · Setup **SAP005** · Processing **SAP007** Labor rqmts / Scheduling: 002 · **SAP001 · SAP003** Labor time | 사용자 입력 확인(화면 캡처 없음 → 8-4 QCI 복사 화면으로 간접 확인) | — |
| 8-3-3 | 능력 상세: 002 "KOCO Packing crew 1 shift" · A · H · 08:00~17:00 · 휴식 1h · 85 · 1 · 유한 스케줄링 ☑ · 여러 공정 ☐ · Overload 빈칸 | ✅ Operating time 6.80 · Capacity 6.80 H | 스크린샷 2026-11-04 14.36.55.png |
| 8-3-4 | Save (Costing 탭 안 누름) | ✅ "Work center WC_PAC05 in plant IC05 was created" | 스크린샷 2026-11-04 14.37.24.png |

KOCO 기준 이유: 라벨·단상자 포장은 사람이 속도를 정함 → 사람 범주·비례 시간 = **Labor(3번째) 칸**. 라우팅 R1~R3 0030 입력 = Setup 20 · Labor 40(1,000개당), Machine 칸 비움. HRMS 버튼(인사 직원 연결)은 HR 모듈 안 써서 안 누름.
PAC 원가 탭(나중): KRPK10 / PACH05 — Setup SAP001 · Labor SAP003.
| 8-3-5 | ⚠️ 발견: WC_QCI05를 PAC에서 복사하는 화면에서 Scheduling 수식·능력 범주가 **비어 있음**(FIL은 MIX 복사 때 SAP001/002가 따라왔음) → **PAC 생성 때 Scheduling 탭이 저장되지 않았던 것** | 스케줄링 수식이 없으면 라우팅에 포장 시간을 넣어도 공정 기간 = 0(부하는 SAP005/007로 따로 계산돼 정상으로 보여서 놓치기 쉬움) | 스크린샷 2026-11-04 14.41.31.png |
| 8-3-6 | 수정: Change(CR02) IC05/WC_PAC05 → Scheduling 002 · **SAP001 Prod.: Setup time · SAP003 Prod.: Labor time** → Save | ✅ "Work center WC_PAC05 in plant IC05 was changed" · 재확인 화면에 002 Person · KOCO Packing crew 1 shift · SAP001 · SAP003 | 스크린샷 2026-11-04 14.46.51.png(입력 중) · 14.47.43.png(저장) · 14.49.00.png(재확인) |

교훈: 탭마다 Enter로 설명 문구가 뜬 것까지 확인한 뒤 저장. 화면 캡처가 없는 탭은 저장 후 Display/Change로 다시 열어 확인.

### 8-4. WC_QCI05 KOCO Quality Inspection — WC_PAC05 복사
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 8-4-1 | 1차: 코드가 **WC_QC105(숫자 1)**로 입력됨 — 확대 비교로 발견(FIL의 알파벳 I와 글자 모양 다름) · 능력 이름도 PAC 것 그대로 · Scheduling 비어 있음(8-3-5) → 저장 전 **Cancel** | ❌ 저장 안 함 | 스크린샷 2026-11-04 14.40.22.png(Default Values: PP01 "Routing/Ref. op. set - internal pro" · Setup MIN · Machine 빈칸 · Labor MIN) · 14.40.31.png(Capacities 002 Person · SAP005 · SAP007) · 14.41.31.png |
| 8-4-2 | 2차: **WC_QCI05(알파벳 I, 확대 비교로 확인)** · 0003 Labor · Copy from IC05/WC_PAC05(Scheduling 수정 후) · Texts·Costing·Technology ☐ → 설명 KOCO Quality Inspection · W05 · INCHEON · 009 · SAP1 · no checking / 능력 002 **"KOCO QC inspector 1 shift"** · A · H · 08~17 · 85 · 1 · 유한 ☑ · Pooled ☐ → **6.80 H** / Capacities 002 Person · SAP005 · SAP007 | ✅ "Work center WC_QCI05 in plant IC05 was created" | 스크린샷 2026-11-04 14.58.18.png(능력 상세) · 14.58.31.png(Capacities) · 14.58.48.png(Basic Data) · 14.59.07.png(저장) |

QCI 원가 탭(나중): KRQC10 / QCIH05 — Setup SAP001 · Labor SAP003. 라우팅 입력: 벌크 검사 B1·B2 0050 = Setup 70 · Labor 0 / 완제품 검사 R1~R3 0040 = Setup 30 · Labor 5(1,000개당).

### Step 8 결과 요약 (11/04 15:00)
| 작업장 | 설명 | 범주 | 능력 | 능력 수식 | 스케줄링 수식 | 원가 탭 |
|---|---|---|---|---|---|---|
| WC_MIX05 | KOCO Mixing(Bulk) | 0001 Machine | 001 KOCO Mixer 1 shift 6.80H | SAP005·SAP006 | SAP001·SAP002 | ✅ Step 14 (KRMX10/MIXH05) |
| WC_FIL05 | KOCO Filling (FG) | 0001 Machine | 001 KOCO Filler 1 shift 6.80H | SAP005·SAP006 | SAP001·SAP002 | ✅ Step 14 (KRPK10/FILH05) |
| WC_PAC05 | KOCO Packing (Label/Carton) | 0003 Labor | 002 KOCO Packing crew 1 shift 6.80H | SAP005·SAP007 | SAP001·SAP003(8-3-6 수정) | ✅ Step 14 (KRPK10/PACH05) |
| WC_QCI05 | KOCO Quality Inspection | 0003 Labor | 002 KOCO QC inspector 1 shift 6.80H | SAP005·SAP007 | SAP001·SAP003 | ✅ Step 14 (KRQC10/QCIH05) |
공통: IC05 · W05 · INCHEON · Usage 009 · SAP1(no checking) · PP01 · MIN · Capacity Responsible A · 플랜트 달력 · 08:00~17:00 휴식 1h · 85% · 1개 · 유한 스케줄링 ☑ · 여러 공정 ☐ · Overload 0 · Backflush ☐
| 8-4-3 | 재확인(Display CR03): WC_QCI05 Scheduling = 002 Person · KOCO QC inspector 1 shift · **SAP001 · SAP003** (Queue time 0) | ✅ | 스크린샷 2026-11-04 15.03.59.png |

### 8-5. 작업장 원가 탭 준비 — CO 담당 마스터 확인 (Fiori Manage Cost Centers / Manage Activity Types, 보기만)
| # | 확인 | 결과 | 스크린샷 |
|---|---|---|---|
| 8-5-1 | 코스트센터 KR05: KRMX10 Mixing Line · KRPK10 Filling & Packaging · KRQC10 Quality Inspection · KRRD10 Research & Developme(20자 잘림) / 유효 **01/01/2026~12/31/9999** / 범주 F·F·H·H / 회사코드 KR05 | ✅ | (채팅 붙여넣기 15:17) |
| 8-5-2 | KRMX10 상세: 표준계층 노드 **KR05_PROD** ✅(CO 담당 표의 K100_STD는 문서만 옛값) · KRW · Person Responsible KYP · Department Production · **Created On 10/26/2026** · **Profit Center 빈칸** ⚠️(설계 PCODM05) | CO 담당 전달: 이익센터 PCODM05 연결 | 스크린샷 2026-11-04 15.18.31.png |
| 8-5-3 | 활동유형 KR05: **FILH05 · MIXH05 · PACH05 · QCIH05** / 유효 01/01/2026~ / 범주 1 Manual entry, manual allocation / 단위 **H (Hour)** ✅ | ✅ 원가 탭 채울 수 있음 | 스크린샷 2026-11-04 15.19.04.png |

정정: 8-2-1에서 "KRPK10 없음(CO 담당 CC 미생성)"으로 적었지만, 코스트센터는 **10/26에 이미 생성**돼 있었음. 14:10 작업장 Costing 탭 F4에서 안 보인 원인은 미확인(F4 검색 조건 문제로 추정).
| 8-5-4 | 원가 탭 시도: Change(CR02) WC_MIX05 → Costing: Start date 11/03→**01/01/2026**(오류 없음) · Cost Center **KRMX10**(Mixing Line 표시) · Setup MIXH05/SAP001 · Machine MIXH05/SAP002 | ❌ **"Activity type MIXH05 not set up for cost center KR05 KRMX10"** → 원인: 코스트센터×활동유형 조합이 2026년에 계획(KP26 활동단가)되지 않음 → **Cancel**(작업장 변경 없음) | 스크린샷 2026-11-04 15.25.24.png |

다음: CO 담당 KP26(Fiori "Edit Prices for Activity Types") 버전 0·2026·기간 1~12 — KRMX10×MIXH05 120,000 · KRPK10×FILH05 80,000 · KRPK10×PACH05 60,000 · KRQC10×QCIH05 70,000 원/H → 그 뒤 작업장 4개 원가 탭 한 번에(시작일 01/01/2026).

## Step 9. BOM (Ch.06 3.4, 11/04) — Fiori "Maintain Bill of Material" 앱 (런치패드에 SAP Menu 트리 없음 → 검색으로 앱 열기)

### 9-0. 부품 자재 확인 (BOM Component F4, Plant = IC05)
| # | 확인 | 결과 | 스크린샷 |
|---|---|---|---|
| 9-0-1 | IC05 자재 **40개** = FG001~FG004(Brand A/B Panthenol · C Niacinamide · D Soothing Moisture Cream 50g) + **PKA01~PKD05 20개**(A Tube/Cap/Seal/Label/Carton · B Jar/Lid/Seal/Label/Carton · C Airless Bottle/Pump/Overcap/Label/Carton · D Custom Tube/Cap/Seal/Label/Carton) + RM001~RM013(Purified Water ~ Hyaluronic Acid) + SF001 Panthenol Cream Bulk · SF002 Niacinamide Cream Bulk · SF003 Centella Soothing Cream Bulk | ✅ BOM 부품 전부 있음. **PM101·PM102는 IC05에 없음**(BOM에 영향 없음) | 스크린샷 2026-11-04 15.47.56.png · 15.48.19.png · 15.48.24.png |

### 9-1. SF001 BOM 1차 저장 실패 → 원인 = 자재 유형 수량/금액 업데이트 미설정(IC05)
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 9-1-1 | Maintain Bill of Material → Create BOM: SF001 · IC05 · Usage 1 · 대체 01 · Selected Date 01/01/2026 · 부품 RM001~RM010(69.7/5/3/10/4/2/3/2.5/0.2/0.6 KG, 전부 Stock item L) · **Base Quantity 100 KG** | 입력 OK | 스크린샷 2026-11-04 15.54.06.png · 15.54.18.png |
| 9-1-2 | Save | ❌ "Consistency check when creating BOM item 0010~0100 was not successful" + **"Material type ROH cannot be used with item category L (plant IC05)"** (BOM 미저장, 번호 00000000) | 스크린샷 2026-11-04 15.56.07.png · 15.57.44.png · 15.57.47.png |
| 9-1-3 | 원인 확인(보기만): SPRO → Logistics - General → Material Master → Basic Settings → Material Types → Define Attributes of Material Types → 유형 선택 → Quantity/value updating | **IC05/ROH = Qty ☐ · Value ☐** ❌ / **IC05/HALB = ☑ ☑** ✅ / **IC05/VERP = ☐ ☐** ❌ (다른 플랜트 MI00·P100 등은 ☑☑) | 스크린샷 2026-11-04 16.06.20.png(ROH) · 16.06.49.png(HALB) · 16.07.20.png(VERP) |
| 9-1-4 | 같은 화면 FERT | **IC05/FERT = Qty ☐ · Value ☐** ❌ → IC05에서 켜진 건 **HALB뿐** | 스크린샷 2026-11-04 16.17.38.png |

의미: IC05에서 원료·포장재가 **재고·금액 관리 대상이 아님** → BOM 재고 품목(L) 불가 + MIGO 입고(초기재고 561 포함)·출고(261)·자재 원가 평가도 안 됨 = MM 담당 영역 문제. 해결 = IC05/ROH·VERP·**FERT** 행에 Qty·Value updating ☑(FERT가 꺼져 있으면 완제품 생산 입고·SD 출하도 불가)(IC05 행만 → 다른 팀 영향 없음) → 그 뒤 MM 담당이 RM·PK 자재에 회계 뷰(평가클래스 3000/3005·가격통제 V) 있는지 확인.
| 9-1-5 | 수정(사용자 결정 "체크하고 회의 때 말하기"): 같은 화면 Edit → **IC05/FERT · IC05/ROH · IC05/VERP 행만 Qty updating ☑ · Value updating ☑** → Save ×3 | ✅ "Data was saved" ×3 · 다른 플랜트 행 변화 없음(MU00/VERP ☐☐ 원래 그대로) · IC05에서 HALB 포함 4개 유형 모두 ☑☑ | 스크린샷 2026-11-04 16.28.30.png · 16.28.38.png(FERT) · 16.29.15.png(ROH) · 16.30.11.png(VERP) |

11/05 회의 MM 담당 전달: IC05 ROH·VERP·FERT 수량/금액 업데이트를 PP가 켰음(IC05 행만) → **RM·PK·FG 자재 회계 뷰(평가클래스 3000/3005/7920·가격통제 V/V/S) 있는지 확인** 필요(꺼져 있던 동안 만든 자재라 회계 뷰가 없을 수 있음 → MIGO·원가계산 막힘).

### 9-2. 벌크 BOM 저장
| # | BOM | 결과 | 스크린샷 |
|---|---|---|---|
| 9-2-1 | **SF001** Panthenol Cream Bulk · IC05 · Usage 1 · 대체 01 · 01/01/2026 · **Base 100 KG** · RM001~RM010 = 69.7/5/3/10/4/2/3/2.5/0.2/0.6 KG(합 100) · 전부 Stock item L | ✅ 저장 · **BOM 번호 00038020** (자재 유형 수정 9-1-5 후 재저장으로 해결) | 스크린샷 2026-11-04 16.38.48.png(부품) · 16.39.04.png(헤더) |
| 9-2-2 | **SF002** Niacinamide Cream Bulk · IC05 · 1 · 대체 01 · 01/01/2026 · Base 100 KG · RM001~RM011 = 72.7/5/3/2/4/2/3/2.5/0.2/0.6/**RM011 5** KG(합 100) | ✅ 저장 · **BOM 번호 00038021** | 스크린샷 2026-11-04 16.46.02.png · 16.46.07.png |
| 9-2-3 | **SF003 대체 01 = V1**(1차 샘플, 반려) · Centella Soothing Cream Bulk · IC05 · 1 · 01/01/2026 · Base 100 KG · RM001~RM010 = 72.7/5/3/2/4/2/3/2.5/0.2/0.6 + **RM012 5**(합 100) · Alternative Text "V1 Sample 1 - rejected" | 저장 전 0120 RM013 0.000 줄 발견 → 삭제 후 ✅ 저장 · **BOM 번호 00038023**(00038022는 건너뜀 — 클라이언트 공용 번호라 다른 팀 생성분으로 추정) | 스크린샷 2026-11-04 16.53.51.png(수정 전) · 16.53.56.png · 16.59.51.png · 16.59.56.png |
| 9-2-4 | **SF003 대체 02 = V2**(2차 샘플, 승인): 목록에서 SF003 선택 → **Create Alternative**(Alternative BOM 2 · Copy Components ☑ · Valid From 11/04 → **01/01/2026** 수정 · Selected Alternative 1 복사) → RM001 71.2 · RM002 5.5 · RM003 3.5로 변경 + **0120 RM013 0.5** 추가(12줄, 합 100) · Base 100 KG · Alternative Text "V2 Sample 2 - approved" | ✅ 저장 · BOM 번호 **00038023 대체 2**(대체 BOM은 번호 공유) · Technical Type **M**(다중 BOM) · From/To Lot Size 0(전 수량 적용) | 스크린샷 2026-11-04 17.10.00.png · 17.10.06.png |

다중 BOM 주의: 대체 01·02 모두 로트 범위 0~0이라 생산버전 없이 MRP를 돌리면 **대체 01(V1)**이 선택됨 → 생산버전(SF003 → 대체 02) + 자재 MRP 4 "Selection Method" = 생산버전 기준(F4 설명으로 확인) 필요 = 생산버전 단계에서 처리.
벌크 BOM 4개 완료: SF001 00038020 · SF002 00038021 · SF003 00038023(01 V1 / 02 V2).

### 9-3. 완제품 BOM
| # | BOM | 결과 | 스크린샷 |
|---|---|---|---|
| 9-3-1 | **FG001** Brand A Panthenol Cream 50g · IC05 · 1 · 대체 01 · 01/01/2026 · 0010 SF001 · 0020~0060 PKA01~PKA05 각 1 EA · SF001 줄 Component Scrap 2.00% | ⚠️ 저장됐지만 **SF001 수량 0.500 KG(10배 오입력, 설계 0.050 KG)** → Edit로 0.05 수정 필요 | 스크린샷 2026-11-04 17.23.01.png(부품) · 17.23.19.png(SF001 줄 상세) |
| 9-3-1a | FG001 수정: Edit → SF001 0.5 → **0.050 KG** → Save · 포장재 5줄 Component Scrap 1%(사용자 입력, 줄 상세 캡처는 없음) | ✅ **BOM 번호 00038025** · Base **1 EA** · 01/01/2026 · 대체 01 | 스크린샷 2026-11-04 17.26.23.png(부품) · 17.26.31.png(헤더) |

계산 확인(FG001 1,000개): SF001 0.050 × 1.02 × 1,000 = 51 kg · PKA01~05 각 1 × 1.01 × 1,000 = 1,010개.
| 9-3-2 | **FG002** Brand B Panthenol Cream 50g: FG001 → **Copy BOM** · 01/01/2026 · SF001 0.050 KG(손실 2% 복사 확인, 사용자) · PKB01~PKB03 | ⚠️ 저장됐지만 **0050 PKC04 · 0060 PKC05(Brand C 라벨·단상자) 오입력** → PKB04 · PKB05로 수정 필요 | 스크린샷 2026-11-04 17.38.59.png |
| 9-3-2a | FG002 수정: 0050·0060 → **PKB04 · PKB05** · 포장재 5줄 Component Scrap 1.00 재입력(사용자) | ✅ 부품 SF001 0.050 · PKB01~05 | 스크린샷 2026-11-04 17.41.14.png |
| 9-3-3 | **FG003** Brand C Niacinamide Cream 50g: Copy BOM · 01/01/2026 · **SF002** 0.050 KG · PKC01~PKC05 각 1 EA · 손실률 SF002 2% · PKC 1%(사용자 재입력) | ✅ 부품 확인 | 스크린샷 2026-11-04 17.48.54(클립보드, PKC01 scrap 0.00 발견) · 17.49.27.png · 17.57.10.png |

⚠️ 발견(트러블슈팅): Fiori Copy BOM 후 **줄의 Component 코드를 바꾸면 그 줄의 Component Scrap이 0.00으로 초기화**됨(코드를 안 바꾼 FG002 SF001 줄만 2% 유지) → 복사 후 바꾼 줄은 손실률 다시 입력. 확인은 부품 표 ⚙(열 설정)에 Component Scrap 열을 추가해 한 화면에서.
| 9-3-4 | **FG004** Brand D Soothing Moisture Cream 50g · IC05 · 1 · 대체 01 · 01/01/2026 · **SF003** 0.050 KG(2%) · PKD01 Custom Tube · PKD02 · PKD03 · PKD04 · PKD05 각 1 EA(1%) | ✅ 저장 · 손실률 FG001~FG004 전부 사용자 확인(벌크 2% · 포장재 1%) | 스크린샷 2026-11-04 18.06.08.png |

### Step 9 결과 요약 (11/04 18:06) — BOM 8개 완료
| BOM | 기준 | 부품 | 번호 |
|---|---|---|---|
| SF001 Panthenol Cream Bulk | 100 KG | RM001~RM010 (10줄) | 00038020 |
| SF002 Niacinamide Cream Bulk | 100 KG | RM001~RM011 (11줄) | 00038021 |
| SF003 대체 01 V1 (반려) | 100 KG | RM001~RM010 + RM012 (11줄) | 00038023/01 |
| SF003 대체 02 V2 (승인) | 100 KG | + RM013 0.5 (12줄) | 00038023/02 |
| FG001 Brand A | 1 EA | SF001 0.050(2%) + PKA01~05(1%) | 00038025 |
| FG002 Brand B | 1 EA | SF001 0.050(2%) + PKB01~05(1%) | (캡처에 번호 없음) |
| FG003 Brand C | 1 EA | SF002 0.050(2%) + PKC01~05(1%) | (캡처에 번호 없음) |
| FG004 Brand D | 1 EA | SF003 0.050(2%) + PKD01~05(1%) | (캡처에 번호 없음) |
공통: IC05 · Usage 1 Production · Valid From 01/01/2026 · Stock item L.
트러블슈팅 4건: ①ROH 품목 범주 L 오류 → IC05 ROH·VERP·FERT 수량/금액 업데이트 꺼짐 발견·수정 ②SF003 V1에 RM013 0줄 → 저장 전 삭제 ③FG001 SF001 0.5(10배) → 0.050 ④FG002 PKC04·05 오입력 → PKB / Copy BOM 후 코드 바꾼 줄 손실률 0 초기화 → 재입력.
다음: 라우팅 5개(B1·B2·R1·R2·R3) → 생산버전(SF003 → 대체 02 필수).

## Step 10. 라우팅 (Ch.06 3.10, 11/04) — Create Routing(CA01, WebGUI) · 확정 표 = `작업장_설계_검토.md` 하단

### 10-1. B1 (SF001/SF002) 1차
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 10-1-1 | 헤더: SF001 · IC05 · 그룹 카운터 1 · 설명 "B1 Bulk routing(SF001/SF002)" · Usage 1 · Status 4 · Lot 0~99,999,999 KG | | 스크린샷 2026-11-04 18.29.18.png(입력 전) |
| 10-1-2 | 공정 0010~0050 · Control key PP01 자동 · Base Qty 1,000 KG · Setup/Machine = 0/30 · 20/160 · 0/120 · 120/0 · 70/– · 0030 상세 **Minimum Wait Time 24 H** | ⚠️ **0050 Bulk inspection 작업장이 WC_MIX05로 들어감(설계 WC_QCI05)** | 스크린샷 2026-11-04 18.52.51.png(0030 대기) · 18.53.05.png · 18.53.13.png |
| 10-1-3 | Save | ✅ "Routing was saved with group **50000001** and material SF001" · ⚠️ 저장 후 초기 화면 **Key Date 11/04/2026** → 라우팅 유효 시작일이 11/04일 가능성(10월 날짜 오더에서 못 찾음) → 01/01/2026 기준 조회로 확인 필요 | 스크린샷 2026-11-04 18.53.19.png |
| 10-1-4 | 1차(카운터 1) 삭제: Change Routing → Routings 목록 → 카운터 1 삭제 → Save (0050 작업장 오류 + Key Date 의심) | 삭제함 | 스크린샷 2026-11-04 19.00.41.png(삭제 전 0030 상세: Min. Wait 24 H · Overlapping 칸 위치) |

### 10-2. B1 재생성 = 그룹 50000001 / **카운터 2**
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 10-2-1 | Create Routing SF001 · IC05 · **Key Date 01/01/2026**(사용자 확인) → 같은 그룹 50000001에 카운터 2 · 헤더 Usage 1 · Status 4 · 설명 "B1 Bulk routing (SF001/SF002)"(Usage 빈칸 오류 동안 설명 칸 잠김 → Usage 입력 후 열림) | | 스크린샷 2026-11-04 19.19.00.png |
| 10-2-2 | 공정: **0001**(⚠️0010 오타) Weighing · 0020 · 0030 · 0040 = WC_MIX05 · **0050 Bulk inspection = WC_QCI05** ✅ · PP01 · Base 1,000 KG · Setup/Machine = 0/30 · 20/160 · 0/120 · 120/0 · 0050 Setup 70 · Labor 0 MIN | ✅ "Routing was saved with group 50000001 and material SF001" · Display 확인 | 스크린샷 2026-11-04 19.35.54.png(저장) · 19.36.32.png · 19.36.42.png |

정정: 저장 후 초기 화면의 Key Date 11/04/2026은 **다음 입력용 기본값(오늘)**이라 라우팅 유효일 증거가 아님 → 10-1-3의 "11/04 유효 가능성" 판단은 근거가 약했음(카운터 1 삭제는 0050 작업장 수정 겸 진행). 유효일 확인은 Display(CA03) Key Date 01/01/2026으로 열리는지로 함.
남은 확인: 카운터 2의 0030 Min. Wait 24 H · Routings 목록에 카운터 1 없음 · 0001 → 0010 번호.
| 10-2-3 | 확인: 카운터 2 · 0030 Detail **Minimum Wait Time 24 H** ✅ · Routings 목록 = **카운터 2 한 줄만**(B1 · IC05 · Usage 1 · Status 4 · Lot 0~99,999,999 KG · **Valid From 01/01/2026**) ✅ · Change Routing에서 0001 → **0010** 번호 수정 | ✅ (번호 수정 후 저장 메시지 캡처 대기) | 스크린샷 2026-11-04 19.39.42.png · 19.39.57.png · 19.41.09.png |
| 10-2-4 | SF002 자재 할당(1차): Change Routing을 **Key Date 11/04/2026(기본값)**으로 열고 Assignment → 2 · SF002 · IC05 → Save | ⚠️ Key Date 01/01/2026 할당 창에 SF002 없음 = 할당이 11/04부터 유효(변경번호 없이 추가한 항목은 Key Date부터 유효) → 01/01에 추가 시 "이미 할당" 오류(오류 중엔 날짜 칸 잠김) | 스크린샷 2026-11-04 19.43.59.png · 19.44.18.png · 19.49.20.png |
| 10-2-5 | 해결: 저장 없이 나감 → Key Date 11/04로 열어 SF002 할당 삭제·저장 → **Key Date 01/01/2026**으로 열어 2 · SF002 · IC05 추가·저장 | ✅ 01/01 할당 창에 SF001 · SF002 두 줄 · **Display Routing SF002 · Key Date 01/01/2026 → B1(50000001/2) 열림** | 스크린샷 2026-11-04 19.53.44.png · 19.55.20.png |

교훈: **Change(CA02)를 열 때도 첫 화면 Key Date를 01/01/2026으로** — 변경번호 없이 새로 넣는 항목(공정·할당)은 Key Date부터 유효. 기존 항목 수정(0001→0010)은 날짜 영향 없음.
B1 완료: 그룹 50000001 / 카운터 2 · SF001·SF002 · 01/01/2026~.

### 10-3. B2 (SF003) = 그룹 50000001 / **카운터 3**
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 10-3-1 | Create Routing SF003 · IC05 · Key Date 01/01/2026 → **Copy from**(Routing 유형 · Material SF001 · Group 50000001 · Counter 2 · Key Date 01/01/2026) → 같은 그룹에 카운터 3으로 생성 · 헤더 "B2 Bulk routing (SF003)" · Usage 1 · Status 4 Released (General) | 저장됨(공정 수정 전에 실수로 저장 → Change로 이어서) | 스크린샷 2026-11-04 19.58.37.png · 20.03.27.png |
| 10-3-2 | Change Routing(Key Date 01/01/2026, 사용자 확인): **0035 Functional ingredient addition** 추가(WC_MIX05 · PP01 · 1,000 KG · Setup 20) · **0040 Setup 120 → 150** · 숙성 대기 0030 → 0035로 이동(사용자 수정 완료 보고, 상세 캡처 없음) | ✅ 공정 6줄: 0010 0/30 · 0020 20/160 · 0030 0/120 · 0035 20/– · 0040 150/– · 0050 WC_QCI05 70 | 스크린샷 2026-11-04 20.09.10.png · 20.09.15.png |

그룹 구성 결정: 벌크 = 그룹 50000001(카운터 2 B1 · 카운터 3 B2), 완제품 = 새 그룹 하나에 R1·R2·R3 카운터. 같은 그룹이어도 자재 할당·생산버전이 카운터별이라 섞이지 않음.

### 10-4. R1 튜브 (FG001·FG004) = **그룹 50000002 / 카운터 1** (11/05 01시)
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 10-4-1 | Create Routing FG001 · IC05 · Group 비움 · **Key Date 01/01/2026** | | 스크린샷 2026-11-05 01.03.45.png |
| 10-4-2 | 헤더 "R1 FG routing - Tube (FG001/FG004)" · 공정 순서 **충진 → 포장 → 세척 → 검사**: 0010 WC_FIL05 Filling, sealing & capping 30/M50 · 0020 WC_PAC05 Labeling & cartoning 20/**L40** · 0030 WC_FIL05 Cleaning after use 60/M4 · 0040 WC_QCI05 FG inspection 30/**L5** · 전부 PP01 · Base 1,000 EA | ✅ | 스크린샷 2026-11-05 01.09.22.png · 01.09.28.png |
| 10-4-3 | 0010 Detail → Overlapping: **Required Overlapping ◉ · Min. Send-Ahead Qty 1000 EA** (Minimum Overlap Time 빈칸) | ✅ | 스크린샷 2026-11-05 01.08.22.png |
| 10-4-4 | Save | ✅ "Routing was saved with group **50000002** and material FG001" | 스크린샷 2026-11-05 01.08.42.png |

참고: 서버 날짜는 미국 중부 시간이라 저장 후 기본 Key Date가 11/04/2026으로 보임(한국 11/05 01시).
| 10-4-5 | FG004 할당: Change Routing FG001 · **Key Date 01/01/2026** → Assignment(창 Key Date 01/01/2026) → 1 · FG004 · IC05 → Save | ✅ FG001 · FG004 두 줄 | 스크린샷 2026-11-05 01.22.15.png · 01.23.23.png |

### 10-5. R2 단지 (FG002) = 그룹 50000002 / **카운터 2**
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 10-5-1 | Create Routing FG002 · IC05 · Key Date 01/01/2026 → Copy from(Routing · FG001 · Group 50000002 · Counter 1 · 01/01/2026) · 헤더 "R2 FG routing - Jar (FG002)" | ✅ "Routing was saved with group 50000002 and material FG002" | 스크린샷 2026-11-05 01.25.43.png · 01.26.25.png · 01.28.16.png · 01.28.34.png |
| 10-5-2 | 0010 Machine 50 → **40** · 0010 Overlapping(Required · 1000 EA) 복사됨 | ✅ 사용자 확인(캡처 없음) | — |
| 10-5-3 | R2 Display 확인: 0010 30/**M40** · 0020 20/L40 · 0030 60/M4 · 0040 30/L5 · 1,000 EA | ✅ | 스크린샷 2026-11-05 01.37.27.png |

### 10-6. R3 에어리스 (FG003) = 그룹 50000002 / **카운터 3**
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 10-6-1 | Create Routing FG003 · IC05 · **Key Date 01/01/2026** → Copy from(FG001 · 50000002 · Counter 1 · 01/01/2026) · 헤더 "R3 FG routing - Airless (FG003)" · 0010 Machine 50 → **60** | ✅ "Routing was saved with group 50000002 and material FG003" | 스크린샷 2026-11-05 01.38.57.png · 01.44.32.png · 01.45.29.png · 01.45.43.png |

### Step 10 결과 요약 (11/05 01:46) — 라우팅 5개 완료
| 라우팅 | 그룹 / 카운터 | 자재 | 공정 (Setup/비례, 분) | 특이 |
|---|---|---|---|---|
| B1 벌크 | 50000001 / 2 | SF001 · SF002 | 0010 0/M30 · 0020 20/M160 · 0030 0/M120 · 0040 120 · 0050 QCI 70 (1,000 KG) | 0030 Min wait 24 H |
| B2 벌크 | 50000001 / 3 | SF003 | + 0035 20 · 0040 150 | 0035 Min wait 24 H |
| R1 튜브 | 50000002 / 1 | FG001 · FG004 | 0010 FIL 30/M50 · 0020 PAC 20/L40 · 0030 FIL 60/M4 · 0040 QCI 30/L5 (1,000 EA) | 0010 Required overlapping 1,000 EA |
| R2 단지 | 50000002 / 2 | FG002 | 0010 M40 | 〃 |
| R3 에어리스 | 50000002 / 3 | FG003 | 0010 M60 | 〃 (복사, 확인 캡처 권장) |
공통: IC05 · Usage 1 · Status 4 · PP01 · Valid From 01/01/2026.
트러블슈팅: B1 카운터 1 = 0050 작업장 MIX 오입력 → 삭제·재생성 / SF002 할당을 Key Date 11/04로 넣음 → 삭제·01/01 재할당 / B2 공정 수정 전 실수 저장 → Change로 이어서.

## Step 11. 생산버전 7개 (Ch.06 3.11, 11/05 02:57) — Production Version: Mass Processing(C223)
조회: Plant IC05 · Key date 01/01/2026 · Material·Group 비움

| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 11-1 | SF003 0001 "SF003 V2 approved" 입력 → Consistency Check | ✅ TL N 50000001/3 "Task list exists" · BOM Alternative **2** Usage 1 "BOM exists" · 01/01/2026~12/31/9999 · 0~99,999,999 KG | 스크린샷 2026-11-05 02.17.55.png · 02.18.08.png |
| 11-2 | 나머지 6줄 입력 중 빈 8번째 줄 클릭 → ❌ "Enter a validity date in the future" → 날짜 넣자 ❌ "Production version not available; maintain material and product.version"(오류 중 화면 잠김) → **Cancel = 오류 난 입력만 취소, 7줄 유지** | 해결 | (채팅 02:36 · 02:41 · 02:44) |
| 11-3 | SF002 버전 **001** 오입력(0001 의도) → 키 칸이라 수정 불가 · 미저장 줄 삭제 시 ❌ "No version 001 for material SF002"(삭제는 저장된 버전만) → **001 그대로 사용**(선택은 유효기간·로트 범위로 하므로 기능 영향 없음) · FG001 설명 오타 FG0001 → FG001 수정 | | (채팅 02:49 · 02:50) |
| 11-4 | 7줄 전체 Consistency Check | ✅ 7줄 모두 E/W 없음: SF001 0001 → 50000001/2 · BOM 1 / SF002 001 → 50000001/2 · BOM 1 / **SF003 0001 → 50000001/3 · BOM 2** / FG001 0001 → 50000002/1 · BOM 1 / FG002 → 50000002/2 / FG003 → 50000002/3 / FG004 → 50000002/1 · 단위 KG/EA | 스크린샷 2026-11-05 02.53.03.png · 02.53.43.png |
| 11-5 | Save | ✅ 7줄 Test 열 초록 · Check date 11/04/2026(서버 미국 시간) · Save 버튼 사라짐 | 스크린샷 2026-11-05 02.57.09.png |

KOCO 기준 이유: SF003은 대체 BOM 01(V1 반려)·02(V2 승인) 두 개 → 생산버전이 **02**를 가리켜야 MRP·생산오더가 승인 처방으로 계산(01은 샘플 이력 기록용). 자재마다 생산버전 1개라 로트 범위 0~99,999,999(어떤 수량이든 선택). R1은 FG001·FG004 공용, B1은 SF001·SF002 공용.
교훈: C223 표에서 마지막 줄 입력 후 Tab/Enter·빈 줄 클릭 금지(빈 줄이 새 입력으로 인식돼 필수 칸 오류). 오류는 Cancel로 그 입력만 취소 가능.
→ 11-6에서 처리함(저장된 001 삭제 후 0001 새로 생성).

# ✅ PP 마스터 데이터 완료 (11/05 03:00)
| 항목 | 개수 | 번호 |
|---|---|---|
| 작업장 | 4 | WC_MIX05 · WC_FIL05 · WC_PAC05 · WC_QCI05 (원가 탭 = CO 담당 KP26 활동단가 후) |
| BOM | 8 | SF001 00038020 · SF002 00038021 · SF003 00038023/01·02 · FG001 00038025 · FG002~004 |
| 라우팅 | 5 | B1 50000001/2 · B2 50000001/3 · R1 50000002/1 · R2 50000002/2 · R3 50000002/3 |
| 생산버전 | 7 | 전부 0001(SF002는 11-6에서 001 → 0001 재생성) · 01/01/2026~ |

### 11-6. SF002 생산버전 001 → 0001 (11/05 03시)
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 11-6-1 | C223 SF002 · Key date 01/01/2026 → 저장된 001 삭제 → Save → 첫 빈 줄에 SF002 / **0001** "SF002 standard" · 01/01/2026~12/31/9999 · 0~99,999,999 · N 50000001/2 · BOM 01 · Usage 1 → Consistency Check | ✅ "Task list exists" (50000001 / 2) · "BOM exists" (대체 1) · KG | 스크린샷 2026-11-05 03.06.05.png |
| 11-6-2 | Save → IC05 · Material 비움 · Key date 01/01/2026 조회 | ✅ **7줄 전부 0001**(001 없음) · SF001/002 → 50000001/2 · SF003 → 50000001/3 BOM 2 · FG001/FG004 → 50000002/1 · FG002 → /2 · FG003 → /3 · To Lot 99,999,999 · Type N | 스크린샷 2026-11-05 03.06.55.png |

## Step 12. 자재 마스터 PP 칸 점검·수정 (11/09) — Display Material / Change Material (플랜트 IC05)
스크린샷 폴더 = `스크린샷/1109_중간확인/`

### 12-1. SF001 수정 완료 (Display Material 재조회로 저장 확인)
| 화면 | 칸 | 수정 전 | 수정 후 | 스크린샷(수정 후) |
|---|---|---|---|---|
| MRP 1 | Lot Sizing Procedure / Fixed Lot Size | EX / 없음 | FX / 1,100 | 스크린샷 2026-11-09 20.27.44.png |
| MRP 2 | Scheduling Margin Key | 빈칸 | 001 | 스크린샷 2026-11-09 20.28.25.png |
| MRP 2 | Safety Stock | 200 | 850 | 스크린샷 2026-11-09 20.28.25.png |
| MRP 3 | Availability Check | 빈칸 | 02 | 스크린샷 2026-11-09 20.29.03.png |
| MRP 4 | Individual/Coll. Req. | 1 | 2 | 스크린샷 2026-11-09 20.29.19.png |
| Work scheduling | Prod. Sched. Profile | 빈칸 | 10 | 스크린샷 2026-11-09 20.29.56.png |
| Work scheduling | Insp.stock | ☐ | ☑ | 스크린샷 2026-11-09 20.29.56.png |

수정 전 화면 = `SF001_수정전_1~5`. 변경 없음(맞음) = PD · M05 · 조달 E · SF05 · 자체 생산 2일 · 입고 처리 3일 · S05 · Batch mgmt ☑ · Version ☑.
MRP 4에 Selection Method 칸 없음 → SF003 V2 선택은 단위테스트 MRP 결과로 확인.

### 12-2. SF002·SF003 점검 결과 (수정 전, `SF002_수정전_1~5` · `SF003_수정전_1~5`)
| 칸 | SF002 현재 → 설계 | SF003 현재 → 설계 |
|---|---|---|
| Lot Sizing | EX 300~1,100 (맞음) | EX 300~1,100 (맞음) |
| Scheduling Margin Key | 빈칸 → 001 | 빈칸 → 001 |
| Safety Stock | 100 → 300 | 0 (맞음) |
| Availability Check | 빈칸 → 02 | 02 (맞음) |
| Individual/Coll. Req. | 1 → 2 | 1 → 2 |
| Prod. Sched. Profile | 빈칸 → 10 | 빈칸 → 10 |
| Insp.stock | ☐ → ☑ | ☐ → ☑ |
| Batch mgmt | ☐ (SF001만 ☑, 10/22 안건 = 벌크 3개) | ☐ (SF001만 ☑, 10/22 안건 = 벌크 3개) |

**12-2 결과:** SF002·SF003 표의 수정값 전부 저장 확인(Display Material 재조회). Batch mgmt / Batch mgmt(Plnt) 둘 다 ☑로 켬. 수정 후 화면 = `SF002_수정후_1~5` · `SF003_수정후_1~5`.

### 12-3. FG001~FG004 점검 결과 (수정 전, `FG00x_수정전_1~5`)
공통 맞음 = PD · M05 · EX · 조달 E · 자체 생산 3일 · 입고 처리 1일 · Safety Stock 0 · Insp.stock ☐. Strategy Group = FG001~003 50(Consumption 2, 30/30) · FG004 20.
| 칸 | FG001 | FG002 | FG003 | FG004 |
|---|---|---|---|---|
| Scheduling Margin Key (→ 001) | 빈칸 | 빈칸 | 빈칸 | 빈칸 |
| Production Storage Location (→ FG05) | 빈칸 | FG05 | FG05 | FG05 |
| Availability Check (→ 02) | 01 | 02 | 02 | 02 |
| Prodn Supervisor (→ S05) | S05 | 빈칸 | S05 | 빈칸 |
| Prod. Sched. Profile (→ 10) | 빈칸 | 빈칸 | 10 | 빈칸 |
| Batch mgmt / Plnt (팀 확인) | ☑ / ☐ | ☑ / ☑ | ☑ / ☑ | ☐ / ☐ |

**12-3 결과:** FG001~004 수정값 전부 저장 확인(Display Material 재조회) — Scheduling Margin Key 001 전체 · FG001 생산 저장위치 FG05·Availability 02·Profile 10 · FG002·FG004 S05·Profile 10. 수정 후 화면 = `FG001_수정후_1~5` · `FG002_수정후_2,5` · `FG003_수정후_2` · `FG004_수정후_2,5`.
Batch mgmt는 미변경(팀 확인 대기): FG001 ☑/☐ · FG002 ☑/☑ · FG003 ☑/☑ · FG004 ☐/☐.

**남은 점검:** 원료 RM001~013 · 포장재 PKA01~PKD05 Individual/Coll. Req. = 2.

### 12-4. 원료·포장재 표본 점검 (RM001·PKA01, 11/09)
| 자재 | Availability Check | Individual/Coll. Req. | Component Scrap | 스크린샷 |
|---|---|---|---|---|
| RM001 | 02 (맞음) | 1 → 설계 2 | 0.00 | `RM001_수정전_3,4` |
| PKA01 | 02 (맞음) | 1 → 설계 2 | 1.00 (BOM 포장재 줄에도 1%) | `PKA01_수정전_3,4` |

나머지 31개는 미확인. 런치패드 검색 'Mass Maintenance' 6건(BOM·작업장 능력·보전계획)엔 자재용 없음, 'Mass Change' 18건은 앞 5건만 봄(자재용 없음).
단위테스트 확인거리: 포장재 소요량이 ×1.01(FG001 40,000 → 40,400)로 나오는지, 자재 마스터 1%와 BOM 1%가 겹치지 않는지.

### 12-5. 원료·포장재 33개 Individual/Coll. Req. 1 → 2 (11/09, Chrome으로 처리·사용자 승인)
대상 = RM001~RM013 · PKA01~PKA05 · PKB01~PKB05 · PKC01~PKC05 · PKD01~PKD05 (플랜트 IC05, Change Material에서 MRP 4만).
결과 = 33개 저장 후 Display Material 재조회로 전부 2 확인. 다른 칸은 변경 없음. 화면 = `RM001_저장직전_MRP4` · `PKD05_수정후_4_MRP4`.
자재 마스터 PP 칸 점검 남은 것 = 완제품 Batch mgmt 팀 확인(FG001 ☑/☐ · FG002·003 ☑/☑ · FG004 ☐/☐).

## Step 13. 계획오더 스케줄링 파라미터 (OPU5, 11/09)
경로 = SPRO → Production → Material Requirements Planning → Planning → Scheduling and Capacity Parameters → Define Scheduling Parameters for Planned Orders. 작업 전 IC05 줄 없음(26줄 = AB00·BD01·DL00·HD00·P102·P103).

| 키 | Scheduling | Generate Capacity Reqs. | Sched. hor.det. | Scheduling Type | Start in the Past | Automatic Log | Max Reduction | 스크린샷 |
|---|---|---|---|---|---|---|---|---|
| IC05 / KD / S05 | ☑ | ☑ | 999 | 2 Backwards | 90 | ☑ | 0 | `OPU5_IC05_KD` |
| IC05 / LA / S05 | ☑ | ☑ | 999 | 2 Backwards | 90 | ☑ | 0 | `OPU5_IC05_LA` |
| IC05 / VP / S05 | ☑ | ☑ | 999 | 2 Backwards | 90 | ☑ | 0 | `OPU5_IC05_VP_수정후` |

Adjust Dates = Adjust basic dates, adjust dep. reqmts to operation date · In Capacity Scheduling = Always basic dates, dep.reqmts to operation dates · 첫 저장 때 VP 두 칸(999·90)이 0 → 수정 후 재조회로 확인(`OPU5_IC05_VP_수정전`).
단위테스트 확인거리: 계획오더 부하가 CM01에 나오는지, 계획오더 날짜.

## Step 14. 작업장 원가 탭 4개 (11/10) — Change Work Center(CR02) Costing 탭
스크린샷 = `스크린샷/1110_원가탭/`

### 14-0. 입력 전 확인 (조회만, 11/10 23시)
| # | 확인 | 결과 | 스크린샷 |
|---|---|---|---|
| 14-0-1 | 활동단가(Activity Type Price Report, KSBT) — 관리회계영역 KR05 · 버전 0 · 2026 · 기간 1~12 | ✅ 4개 조합 모두 있음: KRMX10×MIXH05 **57,098** · KRPK10×FILH05 **34,929** · KRPK10×PACH05 **54,136** · KRQC10×QCIH05 **104,213** 원/H (전부 고정, 가격지시자 3) | `KSBT_활동단가_2026` |
| 14-0-2 | 참고 작업장 DL00/ASSY1000 Costing 탭 | Setup = LABOR / **SAP005** Prod: Setup rqmts · Labor = LABOR / **SAP007** Prod.: Labor rqmts · Activity Unit 빈칸 · Reference ☐ → 원가 탭 수식은 소요량 수식(SAP005·006·007). 8-1·8-2에 적은 SAP001·002·003은 스케줄링용이라 원가 탭에는 안 씀 | `참고_DL00_ASSY1000_Costing` |
| 14-0-3 | WC_MIX05 Costing(Display) | "Assignment does not exist yet" = 원가 연결 없음(11/04 Cancel 그대로) | — |
| 14-0-4 | 라우팅 FG001(50000002/1) 공정 0010~0040의 Activity Type 칸 | 전부 빈칸 — 라우팅을 원가 탭이 비어 있을 때 만들어서 기본값이 안 들어감 → 원가 탭 저장 후 다시 확인 | `라우팅_FG001_활동유형_입력전` |

주의: KSBT는 관리회계영역이 NA00(기본값)으로 잡혀 있으면 "There are no Cost Centers/Activity Types"로 나옴 → Menu → Extras → Set Controlling Area → KR05.
CO 담당 노션 표(50,000·60,000·40,000·35,000)와 시스템 단가가 다름 → CO 담당에게 최종값 확인.

### 14-1. WC_MIX05 (11/10 23:50)
| # | 한 일 | 결과 | 스크린샷 |
|---|---|---|---|
| 14-1-1 | 1차 저장(사용자) → Display 재조회 | Cost Center KRMX10 · Setup = MIXH05 / Reference ☑ / SAP005 저장됨. ⚠️ **Start date 11/03/2026**(01/01/2026 아님) · ⚠️ **Machine 줄 빈칸**(MIXH05 / SAP006 빠짐) → 수정 필요 | `WC_MIX05_Costing_1차저장` |
| 14-1-2 | Reference ☑ 효과 확인: 라우팅 SF001(50000001/2) 공정 조회 | ✅ 0010~0040(WC_MIX05)의 Setup Activity Type 칸에 **MIXH05** 표시(0050 WC_QCI05는 아직 빈칸) → 이미 만든 라우팅도 작업장 값을 읽어 옴. 라우팅 수정 불필요 | `라우팅_SF001_Setup활동유형_참조반영` |
| 14-1-3 | 2차 저장(사용자) → Display 재조회 | Start date **01/01/2026** ✅ · Machine 줄 MIXH05 / ☑ 들어갔으나 수식이 **SAP005**(Setup rqmts)로 저장됨 ⚠️ — 이대로면 준비시간이 두 번 계산되고 비례 시간은 안 잡힘 | `WC_MIX05_Costing_2차저장_Machine수식오류` |
| 14-1-4 | 수정(사용자 요청으로 Chrome에서 처리, 11/11 00:20): Change Work Center → Costing → Machine 줄 Formula SAP005 → **SAP006** → Enter("Prod.: Machine rqmts" 표시) → Save | ✅ "Work center WC_MIX05 in plant IC05 was changed" · Display 재조회로 확인 | `WC_MIX05_Costing_수정_SAP006_저장직전` · `WC_MIX05_Costing_수정_저장메시지` · `WC_MIX05_Costing_저장확인` |

### 14-2. WC_FIL05 · WC_PAC05 · WC_QCI05 (사용자 입력, 11/11 00:20 Display 조회로 확인)
세 작업장 모두 처음 저장한 값이 맞아서 수정 없음. 화면 = `WC_FIL05_Costing_저장확인` · `WC_PAC05_Costing_저장확인` · `WC_QCI05_Costing_저장확인`

### Step 14 결과 요약 (11/11 00:25) — 작업장 원가 탭 4개 완료
| 작업장 | Start date | Cost Center | Setup 줄 | Machine 줄 | Labor 줄 |
|---|---|---|---|---|---|
| WC_MIX05 | 01/01/2026 | KRMX10 Mixing Line | MIXH05 / ☑ / SAP005 | MIXH05 / ☑ / SAP006 | 빈칸 |
| WC_FIL05 | 01/01/2026 | KRPK10 Filling & Packaging | FILH05 / ☑ / SAP005 | FILH05 / ☑ / SAP006 | 빈칸 |
| WC_PAC05 | 01/01/2026 | KRPK10 Filling & Packaging | PACH05 / ☑ / SAP005 | 빈칸 | PACH05 / ☑ / SAP007 |
| WC_QCI05 | 01/01/2026 | KRQC10 Quality Inspection | QCIH05 / ☑ / SAP005 | 빈칸 | QCIH05 / ☑ / SAP007 |
공통: End date 12/31/9999 · Controlling Area KR05 · Activity Unit 빈칸(활동유형 단위 H 사용) · ☑ = Reference · ActType Int.Proc. 빈칸

### 14-3. 라우팅 반영 확인 (Display Routing, Key Date 11/10/2026, 조회만)
Reference ☑ 덕분에 라우팅은 수정하지 않았는데 공정마다 작업장의 활동유형이 표시됨.
| 라우팅 | 공정별 활동유형 (Setup / Machine / Labor) | 스크린샷 |
|---|---|---|
| B1 50000001/2 (SF001·SF002) | 0010~0040 MIXH05 / MIXH05 / — · 0050 QCIH05 / — / QCIH05 | `라우팅_SF001_활동유형_반영` |
| B2 50000001/3 (SF003) | 0010~0040(0035 포함) MIXH05 / MIXH05 / — · 0050 QCIH05 / — / QCIH05 | `라우팅_SF003_활동유형_반영` |
| R1 50000002/1 (FG001·FG004) | 0010 FILH05 / FILH05 / — · 0020 PACH05 / — / PACH05 · 0030 FILH05 / FILH05 / — · 0040 QCIH05 / — / QCIH05 | `라우팅_FG001_활동유형_반영` |
| R2 50000002/2 (FG002) | R1과 같음 | `라우팅_FG002_활동유형_반영` |
| R3 50000002/3 (FG003) | R1과 같음 | `라우팅_FG003_활동유형_반영` |

교훈: 작업장 원가 탭을 라우팅보다 늦게 채우면 기존 공정에는 활동유형이 안 들어감 → 원가 탭에서 Reference ☑ 하면 라우팅이 작업장 값을 읽어 와서 해결됨. 수식은 줄마다 다름(Setup SAP005 · Machine SAP006 · Labor SAP007) — 위 줄 값을 그대로 따라 넣기 쉬우니 Enter 후 Formula Description 문구로 확인.
다음: CO 담당에게 원가 탭 연결 완료 전달(표준원가 계산 가능) + 시스템 단가가 노션 표와 다른 것 확인 → ④단위테스트.

## Step 15. 11~12월 E2E 전 정리 (11/25 밤) — 스크린샷 폴더 = `스크린샷/1125_초기설정/`
배경: 초기재고(11/1) 입고 완료, MM 담당이 자재 2개를 새 코드로 다시 만듦(RM001 → RM001-1 · PKB04 → PKB04-1), 배치는 **완제품 4개만**(원료·포장재·벌크 없음) 팀 확정.

### 15-1. 완제품 배치 켜기 (Change Material → Work scheduling, 사용자 입력)
| 자재 | Batch mgmt / Batch mgmt(Plnt) 결과 | 스크린샷 |
|---|---|---|
| FG001 | ☑ / ☑ (Plnt 칸 추가) | 2026-11-25 20.34.10 |
| FG002 | ☑ / ☑ | 20.34.40 |
| FG003 | ☑ / ☑ (변경 없음) | 20.35.00 |
| FG004 | 1차: Plnt 저장 거부 `Batch management requirement cannot be changed` → Display Errors = **SD 문서 189 / 10**(판매오더 미완료). 일반 칸 ☑는 오류 메시지가 떠도 저장돼 ☑/☐로 엇갈림 → SD 담당이 189 / 10에 거절 사유(Reason for Rejection)를 넣어 닫은 뒤 Plnt ☑ → **☑ / ☑** | 20.35.57 · 20.40.07 · 21.20.34 |

- 배치 레벨(OMCE, 조회만) = **Batch unique at material level** → 공식 기준은 일반 칸, Plnt 칸은 같은 값이어야 함(엇갈리면 화면마다 다르게 동작할 수 있음).
- 남은 일: SD 담당이 189 / 10 거절 사유를 지워 주문을 다시 열기(신용 보류 재발 시 FI 담당 해제).
- 트러블슈팅: SAP는 열린 판매오더·납품이 있으면 플랜트 배치 칸 변경을 막음 → 판매오더 줄을 거절로 닫았다가 다시 여는 방법으로 주문번호 유지.

### 15-2. BOM 부품 코드 교체 (Maintain Bill of Material, 사용자 입력, 변경번호 없음)
| BOM | 줄 | 변경 | 수량 | 스크린샷 |
|---|---|---|---|---|
| SF001 대체 01 | 0010 | RM001 → RM001-1 | 69.7 KG | 21.06.57 |
| SF002 대체 01 | 0010 | RM001 → RM001-1 | 72.7 KG | 21.07.43 |
| SF003 대체 01 (V1) | 0010 | RM001 → RM001-1 | 72.7 KG | 21.08.40 |
| SF003 대체 02 (V2) | 0010 | RM001 → RM001-1 | 71.2 KG | 21.09.22 |
| FG002 대체 01 | 0050 | PKB04 → PKB04-1 · Component Scrap 1.00 재입력 | 1 EA | 21.13.56 |
나머지 줄 수량은 Step 9와 같음. 검증(CS03, Valid From/To 11/01/2026, 조회만): SF001 0010 = RM001-1 · FG002 0050 = PKB04-1, 둘 다 **Valid From 01/01/2026** → 변경번호 없이 바꾼 부품은 BOM 처음 날짜부터 적용(라우팅의 Key Date 문제 없음).

### 15-3. 새 자재 MRP 값 비교 (MM03 MRP 1~4, IC05, 조회만)
| 칸 | RM001 = RM001-1 | PKB04 → PKB04-1 |
|---|---|---|
| MRP 유형 / 담당자 | PD / M05 | PD / M05 |
| 로트 | EX · 반올림 500 | EX · 최소 5,000 · 반올림 1,000 |
| 조달 / 외부조달 저장위치 | F / RM05 | F / PK05 |
| 납기 / 입고 처리 | 14일 / 2일 | 28일 / 0일 |
| 안전재고 | 212 | 0 |
| 가용성 체크 / Indiv/Coll | 02 / 2 | 02 / 2 |
| Component Scrap(자재) | 0.00 | **0.00 → 1.00 (유일한 차이)** |
RM001-1은 옛 자재와 전부 같음. PKB04-1만 자재 마스터 Component Scrap 1.00(PKA01과 같은 값). BOM 줄에도 1.00이 있으므로 BOM 값이 우선 적용돼 중복은 안 되는 것으로 봄 → 단위테스트 때 FG002 소요량(×1.01)으로 확인.

### 15-4. 실적확인 미래 날짜 허용 (OPK4 Define Confirmation Parameters, 11/26 0시, 사용자 입력)
배경: 발표일 12/1 확정 → 12월 시나리오 날짜(12/7 배합 ~ 12/22 출하) 실적을 11/30까지 미리 전기해야 함.
| 플랜트 / 오더 유형 | Dates in Future | 나머지 (변경 없음) | 스크린샷 |
|---|---|---|---|
| IC05 / ZBLK KOCO Bulk Production Order | ☐ → **☑** | 공정 순서·과부족 체크 안 함 · QM 결과 없으면 메시지 | 2026-11-26 00.27.53 |
| IC05 / ZFIN KOCO Finished Goods Order | ☐ → **☑** | 같음 | 2026-11-26 00.28.19 |
(화면은 Change View 상태 캡처 — 저장 메시지는 사용자 확인)

## Step 16. 계획 수요(PIR) 입력 — 12월만 (11/26 0시대, 사용자 입력 · 내가 MD04 조회 검증)
배경: 발표 12/1, 12월 대표 주문 E2E로 전환 → 11월은 가상이라 PIR 미입력. 예측 = 매달 A 40,000 · B 32,000 · C 24,000을 주 1건(금요일 = 그 주 출하일)으로 나눔.
입력: Fiori `Create PIRs`(= MD61) · Material 단위 · Plant IC05 · Version 00 Active · Planning period D(일) · 월 칸(M 11/2026·M 12/2026)은 비움.
| 자재 | 12/04 | 12/11 | 12/18 | 12/24 | 합계 | MD04 확인 |
|---|---|---|---|---|---|---|
| FG001 (A) | 10,000 | 10,000 | 10,000 | 10,000 | 40,000 | ✅ IndReq VSE 4줄, 구간 "Preplanning w/o Ass(embly)" |
| FG002 (B) | 8,000 | 8,000 | 8,000 | 8,000 | 32,000 | ✅ |
| FG003 (C) | 6,000 | 6,000 | 6,000 | 6,000 | 24,000 | ✅ |
FG004(D)는 PIR 없음(판매오더 189만). 재고 0. 스크린샷 = 2026-11-26 00.40.48(FG001 입력 후 계획표).

## Step 17. MRP 실행 ① FG004 (D) — 11/26 01:08, 사용자 실행 · 내가 MD04 조회 검증
앱 = Fiori 런치패드 검색 "MRP" → `Schedule MRP Run`(부제 Run MPS with MRP) = MD02 Single-Item, Multi-Level.
입력: FG004 · IC05 · NETCH · 구매요청 1 · 일정라인 3 · MRP list 1 · Planning mode 1 · Scheduling 2(리드타임 스케줄링 + 능력 계획) · Also Plan Unchanged Components ☑ · Display Material List ☑. ("Please check input parameters" 경고 → ✓ 한 번 더)
결과(통계): 계획 자재 19 · 새 예외 9 · 계획오더 2 · 구매요청 7 · 종속 소요 18 · 능력 소요 10. 스크린샷 = 2026-11-26 01.08.31 · 01.08.48.

| 자재 | MD04 결과 | 판정 |
|---|---|---|
| FG004 | 판매오더 189/10 소요 20,000 (12/21) ← 계획오더 **8728** 20,000 (판매오더 구간, 생산버전 0001, FG05, 12/21 가용) | ✅ 납기 12/22의 자재 가용일 = 12/21(출하 전날) → 일정표 "12/21 완제품 검사 → 12/22 출하"와 맞음 |
| SF003 | 계획오더 **8729** 1,020kg (12/14 가용, STCK = 공용 구간) ← 종속 소요 FG004 12/14 | ✅ 일정표 "12/14 벌크 합격"과 맞음. 개별/집합 2라 판매오더 구간이 아니라 공용 구간 |
| RM012 병풀 | 재고 2 · 종속 소요 51kg(12/04) · 구매요청 10001449 **50kg**(납품 12/11, 재일정 12/04, 예외 30) | ✅ 수량. 날짜는 아래 참고 |
| RM013 히알루론산 | 재고 0.1 · 종속 소요 5.1kg(12/04) · 구매요청 10001450 **5kg**(12/11, 재일정 12/04, 예외 30) | ✅ RM013이 잡힘 = **BOM 대체 02(V2) 사용 확인** |
| PKD01 D 튜브 | 종속 소요 20,200(12/14) · 구매요청 10001444 **21,000**(최소 5,000 · 반올림 1,000, 납품 12/23, 재일정 12/14, 예외 30) | ✅ 수량(손실 1% → 20,200 → 21,000) |
| PKD02~05 | 구매요청 4건(번호 10001445~10001448로 추정, 미조회) | — |
| RM001-1 등 공통 원료 | 구매요청 없음(재고 충분) | ✅ |

날짜 해석:
- **구매요청 납품일이 필요일보다 늦음(예외 30, 재일정 날짜 = 필요일)**: MRP는 오늘(서버 11/25) 기준으로 계산해서 오늘 + 납기 = PKD01 12/23 · RM012/013 12/11. 시나리오상 발주일 11/10은 이미 지난 날짜라 생기는 정상 결과 → MM 담당이 구매오더를 **문서일 11/10 · 납품일 = 필요일 이전**(튜브·캡 12/14, 단상자·원료 11/24)으로 만들면 해소
- **SF003 오더 시작이 12/04로 잡힘**(원료 필요일 12/04): 일정 여유 키 001의 앞뒤 여유가 들어간 기본 일정. 일정표의 실제 배합일은 12/7 → 생산오더 전환 때 12/7 시작으로 맞추면 됨(12/7 + 자체 2일 + 검사 3일 = 12/14 가용)

### 17-2. MRP 실행 ② FG001 · FG002 · FG003 (11/26 01:14~01:16, 같은 입력값) · MD04 조회 검증
| 실행 | 계획 자재 | 새 예외 | 계획오더 생성/변경/삭제 | 구매요청 생성/변경 | 종속 소요 | 능력 소요 | 스크린샷 |
|---|---|---|---|---|---|---|---|
| FG001 | 17 | 2 | 6 / – / – | 0 | 44 | 26 | 01.14.20 · 01.14.29 |
| FG002 | 17 | 12 | 6 / 1 / 1 | 10 / – | 44 (삭제 10) | 26 | 01.15.19 · 01.15.26 |
| FG003 | 18 | 13 | 8 / – / – | 8 / 1 | 68 | 36 | 01.16.07 · 01.16.14 |

| 자재 | MD04 결과 (11/26 조회) | 판정 |
|---|---|---|
| FG001 | 계획오더 **8730~8733** 각 10,000 (12/04·11·18·24, INDR = 예측 구간 · 전환 불가 유형, 생산버전 0001, FG05) ↔ PIR VSE 4줄 | ✅ |
| SF001 | 재고 1,328 · 안전재고 850 → 가용 478 / 종속 소요 FG001 510 + FG002 408 = 주 918kg × 4주(12/01·08·15·21) / 계획오더 **8734**(12/02, 재일정 12/01, 예외 30) · **8740**(12/08) · **8741**(12/15) 각 1,100kg(FX) | ✅ 3회 = 12월 예측 3,672kg − 가용 478 → 1,100 × 3 |
| SF002 | 재고 576 · 안전재고 300 → 가용 276 / 종속 소요 FG003 306kg × 4 / 계획오더 **8746~8749** 각 300kg(12/02·08·15·21, 첫 건 예외 30) | ✅ 최소 로트 300 |
| RM001-1 | 재고 2,858.738 · 안전재고 212 / 종속 소요 SF001 766.7 × 3 · SF002 218.1 × 4 · SF003 726.24 / 구매요청 **10001451 · 10001461 · 10001462** 각 500kg(납품 12/11, 재일정 12/04·07·08, 예외 30) | ✅ 반올림 500 |

해석:
- 원료 구매요청(공통 원료 RM001-1~RM011, FG002·FG003 실행에서 18건 정도)은 **12월 예측 전체(벌크 보충 SF001 3회 + SF002 4회)** 기준. 대표 주문 실행(A·B·C 1건씩 = 기초 벌크로 충분, 벌크 보충 1회 정도)만 보면 공통 원료는 재고로 충분 → MM 담당에게 **실제로 PO로 바꿀 건 D 전용 7건**(PKD01~05 · RM012 · RM013)이라고 전달 필요. 나머지 구매요청은 "예측 기준 계획"으로 열어 둠
- 첫 벌크 계획오더(8734 · 8746)의 예외 30 = 오늘(11/25) 기준으로는 12/01 필요일에 하루 늦음. 대표 주문 A·B·C는 기초 재고로 생산하니 실행에는 영향 없음
- 포장재(PKA·PKB·PKC) 구매요청 없음 = 12월 예측분이 재고로 충분(설계대로)

## Step 18. SF001 보충 생산 ① 생산오더 전환 (11/26 14:05~14:11, 사용자 실행) — 스크린샷 폴더 `스크린샷/1126_생산/`
앱 = 런치패드 검색 "Planned Order" → `Convert Planned Orders to Production Orders`(= CO41 Collective Conversion). 입력: Planning Plant IC05 · Material SF001 · Order Type ZBLK → Run Selection → 8734 한 줄 선택 → **화면 맨 아래 오른쪽 `Convert` 글자 버튼**(위쪽 아이콘 줄에는 전환 버튼 없음).
| # | 결과 | 스크린샷 |
|---|---|---|
| 18-1 | 목록: 8734(11/25~11/27) · 8740(11/30~12/03) · 8741(12/07~12/10), 전부 1,100KG · ZBLK · S05 | 14.05.22 |
| 18-2 | Convert → 팝업 **Cost Calculation "Error calculating costs, see log / Log will be deleted when you save. Do you still want to save?"** → Yes | 14.09.32 |
| 18-3 | ✅ **"Planned order 8734 was converted into production order 1000126"** | 14.11.03 |

생산오더 1000126(조회, CO03): ZBLK · SF001 1,100KG · 상태 **REL PRC CSER MACM SETC**(자동 릴리스됨 · 원가계산 오류 · 자재 가용성 확정 · 정산 규칙 생성) · 기본 일정 11/24~11/27(스케줄 11/24 13:50 ~ 11/26 17:00) · 역방향 · 일정 여유 키 001(앞뒤 0일 · 릴리스 1일).
원가 오류 원인(조회 화면에서 원가 재계산 → Goto → Logs → Cost Calculation → 긴 설명): **CK322 "Consumption account cannot be determined" — COA5 · GBB · 0001/AUF · SF001/평가클래스 7900**.
OBYC 조회(저장 안 함): GBB = BSA 3000·3005·7900·7920 → 139900 · VBR 3000 → 560100 · 3005 → 560200 · 7900 → 560300 · VAX 7920 → 500100 / **AUF 줄 없음** / BSX = 3000 → 120100 · 3005 → 120200 · 7900 → 120300 · 7920 → 120400 (정상).
→ 해결 = FI 자동 계정에 **GBB · 0001 · AUF · 7900 → 560400**, **GBB · 0001 · AUF · 7920 → 560400** 추가(생산오더 입고 상대계정, 팀 FI 계정표 "생산오더 입고 상대계정 560400"). 안 넣으면 벌크·완제품 생산 입고(101)도 같은 오류로 막힘. 추가 뒤 생산오더에서 원가 재계산.
주의(나중): PRD(가격 차이, 정산 때) · VAY(판매오더 재고 출하 매출원가)는 미확인.

### 18-4. GBB-AUF 추가 (11/26 17시대, FI 담당 승인 후 사용자 입력 · 내가 OBYC 조회 검증)
- 사전 확인(FS00 조회): 560400 "생산오더 입고 상대계정"(벌크 및 완제품 생산오더 입고에 따른 재고 상대계정) · COA5 · KR05 · 유형 P Primary Costs or Revenue · 계정그룹 ZMFG · 원가요소 범주 1
- 경로: SPRO → Materials Management → Valuation and Account Assignment → Account Determination → Account Determination Without Wizard → Configure Automatic Postings → Account Assignment → GBB → COA5 (첫 화면에서 Simulation을 누르면 다른 팀 평가영역 AB02 창이 뜸 → Cancel)
- ✅ 결과(OBYC 재조회): **0001 · AUF · 7900 → 560400**, **0001 · AUF · 7920 → 560400** 추가됨, 기존 BSA·VAX·VBR 10줄 그대로
- 다음: 1000126 날짜 변경 저장 → 원가 재계산 → CSER 해소 확인

### 18-5. 1000126 날짜 변경 → 원가 오류 해소 (11/26 17:17, 사용자 입력 · 내가 CO03 조회 검증) — 스크린샷 `17.17.31`(저장 전 Scheduling 화면)
- Change Production Order: Type 2 Backwards → **1 Forwards** · Basic Start **12/01/2026**(End 11/27 그대로면 "Start date must not be later than finish date" → End **12/04/2026**로) → Menu → Functions → Scheduling → "Scheduling carried out" → Save
- ✅ 결과(CO03): 상태 **REL PRC MANC SETC**(CSER 사라짐, 날짜가 바뀌어 MACM → MANC = 가용성 미확인) · Basic 12/01~12/04 · **Scheduled 12/01 08:00 ~ 12/03 11:09** · 릴리스 예정 11/30
- 계획원가(Itemization): 원료 10개 = 6,347,550원(RM001-1 383,350 · RM002 165,000 · RM003 198,000 · RM004 3,850,000 · RM005 396,000 · RM006 770,000 · RM007 231,000 · RM008 220,000 · RM009 55,000 · RM010 79,200, 계정 560100) · 활동 = 579,315원(KRMX10 WC_MIX05 31,404 · 19,014 · 167,468 · 125,616 · 114,196 / KRQC10 WC_QCI05 121,617, 계정 900100 · 900400) · **대변 SF001 560400 = −8,664,700원(표준 1,100kg, 그중 고정 −2,317,700)** → 합계 **−1,737,835원**(계획원가가 표준보다 낮음)
- 18-6 원료 출고 1차 시도(17:27, 스크린샷 `17.27.11`): Post Goods Movement A07 · R08 · 1000126 → **M7064 "Document 000001000126 does not contain any selectable items"**(왼쪽 Orders = Blank). 내가 확인: 구성품 0010 Backflushing ☐ · Movement Allowed ☑ · 상태 REL · 예약 1751/1 · 이동유형 261 · 요구일 12/01 08:00 → 오더 쪽 문제 없음. 내 세션에서 새 MIGO로 같은 값 → **10줄 정상으로 불러와짐**(저장 없이 Exit → No) → 사용자 화면 쪽 문제(같은 문서에 두 번 불러오기 등)로 보고 Restart 후 재시도 안내
- 18-7 ✅ 원료 출고 완료(17:47, 스크린샷 `17.47.51` 입력 화면 · `17.48.02` 결과): **자재문서 4900038747 posted** · 문서일·전기일 **12/01/2026**(서버 날짜 11/26 → 미래 날짜 전기 문제없음) · 10줄 SLoc RM05(Raw Materials) · 예약 1751 · CO03 확인: 10개 구성품 Quantity Withdrawn = 요구수량 전량(RM001-1 766.7 · RM002 55 · RM003 33 · RM004 110 · RM005 44 · RM006 22 · RM007 33 · RM008 27.5 · RM009 2.2 · RM010 6.6) · 상태 **REL PRC GMPS MANC SETC** · 실제원가 560100 "벌크 제조 생산오더에 투입한 원재료 소비원가" **6,347,550원**(계획 재료비와 동일)
  - 막혔던 것 2개: ①이동유형 칸에 `0261` 입력 → M7064(오더의 261 줄과 안 맞아 0줄) → 칸 비우면 기본 261 ②상세에 열린 줄(파란 글씨)은 표 칸 잠김 → 다른 줄 번호를 눌러 풀고 입력. 같은 계정으로 MIGO 두 창이면 나중 창은 전부 잠김
- 18-8 ❌ 실적확인 1차 시도(19:51~19:56, 스크린샷 `19.53.25` · `19.54.31` · `19.54.44` · `19.56.42`): `Enter Production order Confirmation`(= CO15 헤더 확인 화면) · Final Confirmation · Clear Open Reservs ☑ · Yield 1,100 KG · 시작 12/01 08:00 · 종료 12/03 11:09 · 전기일 12/03 → 경고 "Date 12/01/2026 is in the future"(OPK4 허용이라 경고만) → 저장 시 팝업 **"Error in actual cost calculation"** → 로그 **BK 062 "Assign a number range to business transaction RKL."** → CO03 상태 그대로 REL PRC GMPS MANC SETC(**CNF 없음 = 실적확인 저장 안 됨**)
  - 원인(KANK 조회, 저장 안 함): **관리회계 영역 KR05에 CO 전표 번호범위 그룹이 하나도 없음** → RKL(활동 배부)·RKIU 등 모든 CO 거래가 Non-Assigned Elements → 실적확인 활동원가뿐 아니라 나중 **정산(KOAO)** 도 같은 오류 예상 → CO 담당 설정: SPRO → Controlling → General Controlling → Organization → Maintain Number Ranges for Controlling Documents(KANK) → KR05 → 그룹 만들고 RKL·KOAO 등 실제 거래 지정
- 18-9 ❌ 벌크 입고 1차 시도(20:19~20:32, 스크린샷 `20.19.20` · `20.19.32` · `20.31.10` · `20.32.01`): Post Goods Movement A01 · R08 · 1000126 · 101 · SF001 1,100 KG · SLoc SF05 · Stock type **2 Quality Inspection** · 문서일·전기일 12/03 · (줄 1개라 표 OK 잠김 → 상세 맨 아래 Item OK ☑) → Check = 경고 1(문서일 미래) → Post = **오류 "Acct. 120300 for trans./event key BSX, postable directly"**
  - 원인(FS00 KR05 조회, Create/bank/interest 탭 Post Automatically Only): **120300 벌크 재고 ☐** / 120100 원료 ☑ · 120200 포장재 ☑ · 120400 완제품 ☑ → FI 담당이 120300 ☑로 바꿔야 입고 가능
- 18-10 ✅ 120300 Post Automatically Only ☑(FI 담당 승인 후 사용자 FS00 변경, 20:46, 스크린샷 `20.46.43`: 경고 2개 "Keep balance sheet accounts in local currency only"·"you are changing the permitted postings" → 저장) → **벌크 입고 성공 = 자재문서 5000000436**(20:47, 스크린샷 `20.47.43`)
  - 조회 검증: MMBE SF001 SF05 = 사용 가능 1,328 + **검사 재고 1,100kg** · CO03 상태 **REL PRC GMPS MANC PDLV SETC**(PDLV = 부분 납품 표시, 수량은 Delivered 1,100 = 전량) · Confirmed End **12/03/2026**(입고 전기일) · 실제원가 560100 6,347,550 + **560400 −8,664,700**(GBB-AUF 작동) = 합계 −2,317,150 · 하단 메시지 **"Variance variant not allowed"** → 목표원가(Target) 0 = CO 차이 변형 설정 문제(CO 담당)
- ⚠️ CO에 알릴 것: 재료비는 표준과 거의 같음(변동분 6,347,000 vs 6,347,550) · **차이는 전부 고정분 = 표준 2,317,700 vs 오더 활동 579,315원** → 표준원가에는 간접비(오버헤드) 또는 다른 활동단가가 들어갔는데 생산오더에는 없음 → 이대로면 SF001 오더마다 약 −174만 원 유리한 차이가 정산 때 생김(CO 담당 확인)

## Step 19. A·B·C 판매오더 반영 MRP 재실행 (11/26 20:54~20:56, 사용자 실행 · 내가 MD04/MD13 조회 검증) — 스크린샷 `1126_생산/20.54.21 ~ 20.56.07`
- 전제: SD 담당 판매오더 **195 FG001 10,000**(PUREVEIL · FOB Incheon · 경로 ZR07 Incheon > LAX, 처음엔 납기 12/10이 도착일로 계산돼 출고일 11/26 → **도착 12/30으로 수정 → 출고·필요일 12/10**) · **196 FG002 9,000**(필요일 12/10) · **197 FG003 6,000**(필요일 12/14)
- 입력: Schedule MRP Run(MD02) · NETCH · 구매요청 1 · 일정라인 3 · MRP list 1 · Planning mode 1 · Scheduling 2 · FG001 → FG002 → FG003. FG001 실행 통계: 자재 17 · 예외 11 · 계획오더 생성 1 · 삭제 1 · 구매요청 변경 15 · 종속소요 생성 6/삭제 6 · 능력소요 생성 4
- 결과(MD04, 판매오더 구간):

| 판매오더 | 새 계획오더(SO) | 생산 시작 ~ 종료 | 가용일 | 예측 소비 결과 |
|---|---|---|---|---|
| 195 FG001 10,000 | **8752** | 12/07 09:27 ~ 12/08 17:00 | 12/10 | 12/04 예측 계획오더 8730 삭제 |
| 196 FG002 9,000 | **8753** | 12/07 12:44 ~ 12/08 17:00 | 12/10 | 12/04 8736 삭제 · 12/11 8737 8,000 → **7,000**(예측 초과 1,000 장면) |
| 197 FG003 6,000 | **8754** | 12/09 13:20 ~ 12/10 17:00 | 12/14 | 12/11 8743 삭제 |

- 세 건 모두 Conversion Ind. ☑(생산오더 전환 가능, 예측용 INDR은 전환 불가) · 저장위치 FG05 · 생산버전 0001
- ⚠️ MRP는 무한 능력 → **A·B가 12/07~08 같은 충진 라인에 겹침**, C도 12/09 시작으로 B와 겹침 → 생산오더 전환 뒤 일정표대로 조정 제안: A 12/07 그대로 · **B 시작 12/08** · **C 시작 12/10**(가용 12/14 유지) = 발표용 "능력 평준화" 장면

### 19-2. 판매오더 계획오더 → 생산오더 전환 (11/26 21:16~21:17, 사용자 실행 · 내가 CO03 조회 검증) — 스크린샷 `21.10.23` · `21.16.31` · `21.17.06` · `21.17.58`
- 앱 `Convert Planned Orders to Production Orders`(CO41): Material 칸에 하나씩(FG001 → FG002 → FG003) · Order Type ZFIN → 목록엔 판매오더 계획오더 1줄만 나옴(예측용 INDR은 전환 불가라 안 보임)
- 결과: **8752 → 1000127(A, FG001 10,000)** · **8753 → 1000128(B, FG002 9,000)** · **8754 → 1000129(C, FG003 6,000)** · 원가 오류 팝업 없음
- CO03: 세 건 모두 상태 **REL PRC BCRQ MACM SETC**(CSER 없음 = 원가 정상, BCRQ = 입고 때 배치 번호 필요, MACM = 자재 가용 확인) · 판매오더 연결: 195 PUREVEIL(Los Angeles) Req.DDate **12/31** · 196 ONGYEOL(Seoul) 12/11 · 197 LUMERIN(Seongnam) 12/15
- 일정(전환 직후 = MRP 값 그대로): 1000127 12/07 09:27 ~ 12/08 17:00 · 1000128 12/07 12:44 ~ 12/08 17:00 · 1000129 12/09 13:20 ~ 12/10 17:00 → B·C 조정 예정(B 시작 12/08 · C 시작 12/10, Forwards)

### 19-3. B·C 생산오더 일정 조정 = 충진 라인 겹침 해소 (11/26 21:22, 사용자 입력 · 내가 CO03 조회 검증) — 스크린샷 `21.22.03`(B 입력 중) · `21.22.29`(C Scheduling 후)
- Change Production Order: Type 1 Forwards · Basic Start 변경 → Functions → Scheduling → Save

| 오더 | Basic | Scheduled(저장 후) | 판매오더 필요일 |
|---|---|---|---|
| 1000127 A | 12/07 ~ 12/09 (그대로) | 12/07 09:27 ~ 12/08 17:00 | 195 → 12/10 |
| 1000128 B | **12/08 ~ 12/10** | **12/08 08:00 ~ 12/09 12:15** | 196 → 12/10 |
| 1000129 C | **12/10 ~ 12/14** | **12/10 08:00 ~ 12/11 11:39** | 197 → 12/14 |

- 상태: A REL PRC BCRQ MACM SETC / B·C REL PRC BCRQ **MANC** SETC(날짜 변경으로 가용성 재확인 전)
- = 확정 일정표(12/7 A 충진 → 12/8 B → 12/10 C)와 일치. A와 B가 12/08에 반나절 겹침(A 포장·검사 단계 vs B 충진)은 허용 범위

## Step 20. SF001 검사 합격(321) 1차 시도 = 잘못된 이동유형 (11/26 21:29, 스크린샷 `21.29.03` · `21.29.21`)
- Post Goods Movement A08 Transfer Posting · R10 Other · 헤더 이동유형 321로 변경(“Change to Default Values” 안내 = 새 줄부터 적용, 이미 넣은 줄은 그대로) · 12/08 · SF001 1,100 KG · IC05 SF05 → SF05 → **자재문서 4900038754 posted**
- ❌ 조회 결과: MIGO 표시(A04)에서 품목 Where 탭 이동유형 = **301 "TF trfr plnt to plnt"**(321 아님) → 사용 가능 → 사용 가능으로 같은 위치 이동 = 재고 변화 없음(MMBE 그대로 사용 가능 1,328 · 검사 재고 1,100 · 예약 969)
- 원인: 줄을 먼저 넣고 헤더 이동유형을 나중에 바꿔서 품목엔 기본값 301이 남음
- 처리 제안: ①4900038754 취소(A03 Cancellation → 302, 재고 영향 없음, 기록 정리용) ②Restart 후 새 줄에서 Where 탭 이동유형 321 확인하고 다시 전기
- ✅ 재처리(21:3x, 사용자): 4900038754 취소(A03, 302) → Restart 후 줄 넣기 전 헤더 321 확인 · Where 탭 321 확인 → 전기 성공 → **MMBE SF001 SF05 = 사용 가능 2,428 · 검사 재고 0 · 예약 969**(A·B 생산오더 벌크 예약) — 취소·321 문서 번호는 미조회

## Step 21. 1000126 실적확인 재시도 성공 (11/27 15:37, CO 담당 번호범위 설정 후 · 사용자 입력 · 내가 CO03 조회 검증) — 스크린샷 폴더 변경 `스크린샷/1127_생산2/` (`15.37.08` 입력 · `15.37.22` 결과)
- 입력: Final Confirmation · Clear Open Reservs ☑ · Yield 1,100 KG · 시작 12/01 08:00 · 종료 12/03 11:09 · 전기일 12/03 → **"Confirmation of order 1000126 saved"**
- CO03: 상태 **REL CNF PRC GMPS MANC PDLV SETC**(CNF 추가) · Confirmed Start 12/01 08:00 · End 12/03
- 실제원가(Target/Actual): 560100 원료 6,347,550 · **900100 KRMX10/MIXH05 배합 활동 1,830,791** · **900400 KRQC10/QCIH05 검사 활동 486,465** · 560400 입고 −8,664,700 → **잔액 106원**(표준원가와 거의 일치)
  - 어제 계획원가의 활동 579,315원(→ −174만 차이)과 달리 실제 활동원가가 2,317,256원 = 표준 고정분 2,317,700원과 같음 → CO 담당이 활동단가를 조정한 것으로 보임(확인 필요). 남은 차이: 재료 +550 · 활동 −444
  - 화면 하단 "Variance variant not allowed"(목표원가 0)는 그대로 → 차이 분석 전에 CO 설정 필요
- = SF001 보충 생산 1000126 실행 단계 끝(남은 것 = 오더 정산 KO88, 월말)

## Step 22. A·B·C 구성품 출고 261
### 22-1. A 1000127 출고 (11/27 15:5x, 사용자 전기 · 내가 CO03 조회 검증) — 전기일 12/07
- CO03 구성품: SF001 510 KG(SF05) · PKA01~PKA05 각 10,100 EA(PK05 직접 입력) → **Quantity Withdrawn = 요구수량 전량(6줄)** · 상태 **REL PRC BCRQ GMPS MACM SETC**(GMPS 추가) · 자재문서 번호는 미조회
- 포장재 10,100 = 10,000 × (1 + 손실 1%)
### 22-2. B·C 출고 예정값 (CO03 구성품 조회)
| 오더 | 전기일 | 벌크 | 포장재 (PK05) |
|---|---|---|---|
| 1000128 B FG002 9,000 | 12/08 | SF001 459 KG (SF05) | PKB01 · PKB02 · PKB03 · **PKB04-1** · PKB05 각 **9,090** |
| 1000129 C FG003 6,000 | 12/10 | **SF002** 306 KG (SF05) | PKC01~PKC05 각 6,060 |
- PKB04-1 = 9,090(BOM 품목 손실 1% 적용, 자재 쪽 1%와 중복 아님 = 손실 1% 검증 장면 OK) · SF002 재고 576 → C 306 출고 후 270(안전재고 300 밑 → MRP 보충 제안 예상)
### 22-3. B·C 출고 결과 (11/27, 사용자 전기 · 내가 CO03 조회 검증)
- 1000128 B: 상태 REL PRC BCRQ **GMPS** MANC SETC · SF001 459 · PKB01 · PKB02 · PKB03 · **PKB04-1 9,090** · PKB05 = **Quantity Withdrawn 전량** · 요구일 12/08 08:00 → **손실 1% 이중 적용 없음 검증 완료**(9,090, 이중이면 9,181)
- 1000129 C: 상태 REL PRC BCRQ **GMPS** MANC SETC · SF002 306 · PKC01~05 각 6,060 = 전량 · 요구일 12/10 08:00
- 자재문서 번호는 미조회. 다음 = 실적확인 A(12/08) · B(12/09) · C(12/11) → 완제품 입고(배치 번호, 판매오더 재고)

## Step 23. A·B·C 실적확인 (11/27 16:01~16:05, 사용자 저장 · 내가 CO03 조회 검증) — 스크린샷 `1127_생산2/16.01.59` · `16.04.02` · `16.05.38`(저장 직전 화면)
- 입력: Final · Clear Open Reservs ☑ · A 10,000 (12/07 09:27~12/08 17:00, 전기 12/08) · B 9,000 (12/08 08:00~12/09 12:15, 전기 12/09) · C 6,000 (12/10 08:00~12/11 11:39, 전기 12/11)
- CO03 상태: 1000127 **REL CNF PRC BCRQ GMPS MACM SETC** · 1000128·1000129 **REL CNF PRC BCRQ GMPS MANC SETC** · Confirmed Start A 12/07 09:27 · B 12/08 08:00 · C 12/10 08:00
- A 1000127 실제원가: 560200 포장재 8,383,000 · 560300 벌크 4,017,270(510 × 7,877) · 900200 충진 KRPK10/FILH05 1,467,008 · 900300 포장 KRPK10/PACH05 1,515,808 · 900400 검사 KRQC10/QCIH05 555,663 = **15,938,749원** ↔ 표준 FG001 1,593.88 × 10,000 = 15,938,800 → 입고 후 차이 약 −51원 예상
- 다음 = 완제품 입고 101(배치 번호 필요 BCRQ, 판매오더 재고 예상)

## Step 24. 완제품 입고 101 (판매오더 재고 + 배치)
### 24-1. A 1000127 입고 (11/27 16:16, 사용자 전기 · 내가 조회 검증) — 스크린샷 `1127_생산2/16.16.30`(입력) · `16.16.49`(결과)
- 입력: A01 · R08 · 1000127 · 12/08 · FG05 · Batch **A1208-01** · Where 탭 = 이동유형 **101 E "GR for sales ord.st."** · 판매오더 **195 / 10** · Unrestricted-Use → **자재문서 5000000438**
- MMBE FG001: FG05 → 배치 A1208-01 → **Sales Order Stock 10,000** ✅(배치 + 판매오더 전용 재고 장면 완성)
- CO03: 상태 REL CNF PRC BCRQ GMPS MACM **PDLV** SETC · Delivered 10,000
- ⚠️ 원가: 560400 입고 = **−13,280,000 (개당 1,328원)** ≠ FG001 표준가 **1,594원**(MM03 Accounting 1: 표준가 1,594 · 평가클래스 7920 · VC: Sale Ord. Stk 빈칸 · 가격결정 2 · 플랜트 재고 0) → 오더 잔액 **+2,658,749원**(실제 15,938,749 − 입고 13,280,000)
  - 해석: 판매오더 재고(E)가 **별도 평가**되고, 그 가격이 표준가가 아니라 소요 등급(requirements class)의 평가 전략으로 정해진 것으로 보임(1,328 = 전환 시점 생산오더 계획원가 13,280,000 ÷ 10,000으로 추정 — 활동단가 바뀌기 전 값, 미검증)
  - 영향: 정산 때 A 오더 차이 약 +266만 원 · 출하 매출원가도 1,328원 기준 → **CO 담당 확인 필요**(평가 전략을 표준가로 둘지, 판매오더 원가 추정을 쓸지)

## Step 25. D(판매오더 189) 전용 자재 확인 (11/27, MD04 · MB51 조회만)
- MM 담당이 PO·입고까지 완료: **PKD01~PKD05 각 21,000 EA 입고(101, 전기일 12/14/2026, PK05)** — 자재문서 5000000435(PKD01~04) · 5000000434(PKD05) · PO 번호 미조회
- MD04: PKD01·02·05 재고 21,000 · FG004 소요 12/14 **20,200**(손실 1%) → 남는 800 / RM012 재고 51.948kg · SF003 소요 12/04 51 / RM013 재고 6.097kg · 소요 5.1 (RM012·013 입고일·문서 미조회)
- 계획오더 그대로: **SF003 8729 1,020 KG(STCK = 공용 재고, 가용 12/14)** · **FG004 8728 20,000(SO 189/10, 가용 12/21)**
- 다음 = 8729 → ZBLK 생산오더(시작 12/07 Forwards로 조정) · 8728 → ZFIN 생산오더(충진 12/15~18 → 검사 → 12/21 가용 → 12/22 출하)

### 25-2. D 계획오더 → 생산오더 전환 (11/27 16:36~16:37, 사용자 · 스크린샷 `1127_생산2/16.36.48` · `16.37.15`)
- **8729 → 1000130 (SF003 1,020 KG, ZBLK)** · 전환 목록 값: 오프닝 12/03 · 시작 12/04 · 종료 12/09 → 사용자가 시작 12/07로 조정 중
- **8728 → 1000131 (FG004 20,000 EA, ZFIN)** · CO03: 상태 REL PRC BCRQ MACM SETC · Basic 12/14~12/18 · **Scheduled 12/14 14:26 ~ 12/17 17:00** · Backwards
  - ⚠️ 판매오더 칸 = **20000000 / 10**(견적 번호, 고객 1003252 MELLOWDEW Busan · Req.DDate 12/22) — MD04 FG004도 구간(CustSt)이 20000000/10이고 그 안에 CusOrd 189/10 · 계획오더 8728이 함께 있음 → D 판매오더 재고는 189가 아니라 **견적 20000000/10 번호로 관리**되는 것으로 보임(같은 구간이라 출하도 이 재고를 쓸 것으로 예상, 미검증) → 입고 Where 탭에 20000000/10 보여도 정상 · SD 담당 출하 때 참고
- 제안: 1000131 Forwards · 시작 **12/15**(12/14 SF003 합격·튜브 도착 다음 날, 확정 일정표 12/15~18 충진·포장)

### 25-3. D 생산오더 일정 조정 저장 (11/27 16:4x, 사용자 · 내가 CO03 조회 검증)
| 오더 | Basic | Scheduled | 상태 |
|---|---|---|---|
| 1000130 SF003 1,020 KG | 12/07 ~ 12/10 | **12/07 08:00 ~ 12/09 11:42** (Forwards) | REL PRC MANC SETC |
| 1000131 FG004 20,000 EA | 12/15 ~ 12/21 | **12/15 08:00 ~ 12/18 10:33** (Forwards) | REL PRC BCRQ MANC SETC |
- = 확정 일정표(12/7 SF003 배합 → 12/9 입고 → 12/14 합격 → 12/15~18 D 충진·포장 → 12/21 검사 → 12/22 출하)와 일치. Basic 시간 00:00은 정상(일 단위), 실제 시간은 Scheduled 칸
- 1000130 구성품 12줄(합 1,020kg, 저장위치 빈칸 → RM05): RM001-1 726.24 · RM002 56.1 · RM003 35.7 · RM004 20.4 · RM005 40.8 · RM006 20.4 · RM007 30.6 · RM008 25.5 · RM009 2.04 · RM010 6.12 · **RM012 51**(재고 51.948, RM05) · **RM013 5.1**(재고 6.097, RM05) = BOM V2(히알루론산 포함) 사용 확인

## Step 26. D 벌크 SF003 생산 (1000130)
### 26-1. 원료 출고 261 (11/27, 사용자 전기 · 내가 CO03 조회 검증) — 전기일 12/07
- 상태 **REL PRC GMPS MANC SETC** · 12줄 Quantity Withdrawn = 요구수량 전량(RM001-1 726.24 … RM012 51 · RM013 5.1, 합 1,020kg) · 요구일 12/07 08:00 · 자재문서 번호 미조회
- 다음: 실적확인(12/07 08:00 ~ 12/09 11:42, 전기 12/09) → 입고 101(12/09, SF05 검사 재고) → 321(12/14)
### 26-2. 실적확인 · 입고 101 · 검사 합격 321 (11/27 17시대, 사용자 · 내가 조회 검증)
- CO03 1000130: 상태 **REL CNF PRC GMPS MANC PDLV SETC** · Delivered 1,020 · Confirmed 12/07 08:00 ~ 12/09 · 입고 자재문서 5000000439(추정, 사용자 화면 목록)
- 321(12/14): R10 Other라 자재·수량 직접 입력(Detail data → Transfer Posting 탭) → MMBE SF003 SF05 = **사용 가능 1,020 · 검사 재고 0 · 예약 1,020**(D 1000131) ✅
- 다음 D 1000131 출고(12/15) 구성품: SF003 1,020 KG(SF05 지정) · PKD01~05 각 20,200 EA(PK05 입력)
- B·C 완제품 입고는 아직(MMBE FG002 재고 없음)

### 24-2. B·C 완제품 입고 (11/27 17:3x, 사용자 · 내가 MMBE 조회 검증)
- 처음 "Movement type is not defined" → 검사 합격 때 기본값을 321로 바꾼 영향으로 A01/R08 기본 이동유형이 비어 있었음 → 오더 번호 옆 칸에 **101** 직접 입력 후 Execute
- MMBE: **FG002 FG05 → B1209-01 → Sales Order Stock 9,000** · **FG003 FG05 → C1211-01 → Sales Order Stock 6,000** ✅ (자재문서 번호 미조회, 단가는 A처럼 판매오더 재고 별도 평가일 것 — CO 담당 확인 대기)

## Step 27. D 완제품 FG004 (1000131)
- 출고 261(12/15): 상태 GMPS · SF003 1,020 · PKD01~05 각 20,200 = **전량 출고** ✅
- 실적확인(12/15 08:00 ~ 12/18 10:33, 전기 12/18): 상태 **REL CNF PRC BCRQ GMPS MANC SETC** · Confirmed Start 12/15 08:00 ✅
- 다음 = 완제품 입고 101(12/18, Batch D1218-01, Where 탭 E · 20000000/10 예상)
- ✅ 입고 101(12/18, 사용자 전기 · 내가 조회 검증): MMBE **FG004 FG05 → D1218-01 → Sales Order Stock 20,000** · CO03 상태 **REL CNF PRC BCRQ GMPS MANC PDLV SETC** · Delivered 20,000 · Confirmed 12/15 08:00 ~ 12/18
- 원가(Target/Actual): 560200 포장재 24,846,000 · 560300 벌크 8,301,780(1,020 × 8,139) · 900200 충진 2,724,443 · 900300 포장 2,959,290 · 900400 검사 903,317 = **39,734,830원** ↔ 표준 FG004 1,986.73 × 20,000 = 39,734,600 (차이 230원)
  - ⚠️ **입고 대변(560400) 줄이 없음** = A·B·C와 다름 → 정산 규칙 확인: **SDI(판매문서 품목) 20000000 / 10 · 100% · FUL** → D는 판매오더(견적 20000000/10)가 원가 수집 대상(OKKP Sales Order, 비평가 판매오더 재고로 추정) → 월말 정산 때 39.7M이 자재가 아니라 판매문서 품목으로 넘어감 → CO 담당이 판매오더 원가·결과 분석(매출원가) 처리
- **= 12월 대표 주문 PP 실행 단계 전부 완료**(SF001 1000126 · A 1000127 · B 1000128 · C 1000129 · SF003 1000130 · D 1000131). 남은 것 = 월말 정산(KO88) · CO 담당 판매오더 재고 단가(A·B·C 1,328 등) · SD 담당 출하

## Step 28. 기술적 완료(TECO) — 정산 전 (11/29, 사용자 입력 · 내가 CO03 조회 검증)
- 계기: CO 담당 정산 테스트에서 A·B·C KD258 "최종입고 또는 기술적 완료 필요"(잔액 합계 6,770,185원) · D 1000131은 테스트 통과(SDI 20000000/10, 39,734,830원)
- 입력: Change Production Order(CO02) → Menu → Functions → Restrict Processing → Complete Technically → Save
| 오더 | 자재 | 수량(입고) | CO03 상태 |
|---|---|---|---|
| 1000126 | SF001 | 1,100 KG | **TECO** CNF PRC GMPS MANC PDLV SETC |
| 1000127 | FG001 (A) | 10,000 EA | **TECO** CNF PRC BCRQ GMPS MACM PDLV SETC |
| 1000128 | FG002 (B) | 9,000 EA | **TECO** CNF PRC BCRQ GMPS MANC PDLV SETC |
| 1000129 | FG003 (C) | 6,000 EA | **TECO** CNF PRC BCRQ GMPS MANC PDLV SETC |
| 1000130 | SF003 | 1,020 KG | **TECO** CNF PRC GMPS MANC PDLV SETC |
| 1000131 | FG004 (D) | 20,000 EA | REL CNF PRC BCRQ GMPS MANC PDLV SETC (일부러 안 함 — CO 담당 테스트 통과 상태 유지) |
- 다음 = CO 담당 정산 재테스트(KKS2·KO88) · 다음 막힘 후보 = OBYC PRD(11/28 조회 때 비어 있음)
