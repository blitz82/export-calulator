# 통합조직 공동정산 수출실적 관리

Windows에서 실행하는 한국어 공동정산 업무 프로그램입니다. 실행 파일은 로컬 서버를 시작하고 전용 창에서 업무 화면을 엽니다. 사용 중 인터넷 연결은 필요하지 않습니다.

## 실행

`EPMS-Windows-x64-Lite-v2.0.7.zip` 또는 `EPMS-Windows-x64-Portable-v2.0.7.zip` 전체를 쓰기 가능한 로컬 폴더에 풀고 맨 위의 `프로그램 시작.exe`를 실행합니다. `_internal` 폴더도 함께 보관하세요. 두 배포판 모두 OCR 엔진과 한국어·영어 모델을 포함합니다. 경량판은 PC에 설치된 WebView2 Runtime을 사용하며, 무설치판은 고정 WebView2 Runtime을 포함합니다.

스캔 OCR은 PowerShell 실행 정책이나 Windows OCR 언어팩에 의존하지 않으며 별도 설치·모델 다운로드·인터넷 연결이 필요하지 않습니다. 기본 자료는 실행 파일 옆 `data/epms.db`에 저장됩니다. 메인 메뉴의 **백업하기** 또는 종료할 때 **예**를 선택하면 `data/backup`에 날짜와 시간이 표시된 사본이 저장됩니다. 무설치판은 처음 실행할 때 포함된 Microsoft WebView2 사용약관을 확인합니다. 다운로드는 [GitHub 최신 릴리스](https://github.com/blitz82/export-calulator/releases/latest)에서 제공합니다.

개발 환경은 Python 3.12와 Node.js 24를 사용했습니다.

```powershell
python -m pip install -r requirements-dev.txt
npm ci
npm run build
.\run.ps1 -NoBrowser
```

소스에서 전용 창을 실행하려면 `build/WebView2`에 공식 x64 고정 런타임을 푼 후 `run.ps1`을 실행합니다.

| 문서 | 내용 |
| --- | --- |
| [USER_MANUAL](docs/USER_MANUAL.md) | 업무 순서와 입력 방법 |
| [ADMIN_MANUAL](docs/ADMIN_MANUAL.md) | 정책, 백업, 복원 |
| [MEMBER_CONTRACTS](docs/MEMBER_CONTRACTS.md) | 회원사 계약 등록, PDF 근거, 회원사 연결도 |
| [SETTLEMENT_WORKFLOW](docs/SETTLEMENT_WORKFLOW.md) | 공동선별 증빙, 선 연결, 잔량·비용 배부, 참고 계산과 PDF |
| [BUSINESS_RULES](docs/BUSINESS_RULES.md) | 회원자격과 계산 기준 |
| [IMPORT_MAPPING](docs/IMPORT_MAPPING.md) | 제공 파일 분석과 가져오기 열 |
| [ARCHITECTURE](docs/ARCHITECTURE.md) | 실행 구성과 처리 흐름 |
| [DATA_MODEL](docs/DATA_MODEL.md) | 테이블과 이력 |
| [AUDIT_GUIDE](docs/AUDIT_GUIDE.md) | 실행번호와 원본 추적 |
| [DEVELOPER_GUIDE](docs/DEVELOPER_GUIDE.md) | 테스트와 배포 빌드 |
| [ERROR_CODE_REFERENCE](docs/ERROR_CODE_REFERENCE.md) | 구현된 검증 코드 |
| [DEVELOPMENT_STATUS](docs/DEVELOPMENT_STATUS.md) | 인수검사 범위와 남은 항목 |
| [Smart OCR 안내](docs/OCR_REVIEW_WORKFLOW.md) | PDF 자동입력, 원본 대조, 보완 템플릿 |
| [v2.0.7 메뉴·종료 시 데이터 백업](docs/RELEASE_2_0_7.md) | 로컬 DB 백업과 Windows 경량판·무설치판 |
| [v2.0.6 OCR 포함 통합판](docs/RELEASE_2_0_6.md) | 별도 OCR 설치 없이 사용하는 단일 배포판 |
| [v2.0.5 OCR 처리 표시](docs/RELEASE_2_0_5.md) | PDF 처리 중 점멸 표시 |
| [v2.0.4 표시 방식 복원](docs/RELEASE_2_0_4.md) | 이전 글자·버튼 크기 및 연결도 매칭 복원 |
| [v2.0.3 사용성 보완](docs/RELEASE_2_0_3.md) | 계약 확인·입력 보존·가독성·목록 매칭·자동 배분 |
| [v2.0.2 변경 기록](docs/RELEASE_2_0_2.md) | 새 기능, 마이그레이션과 스캔 제약 |
| [종전 공동선별 설계 보관](docs/sorting/IMPLEMENTATION_STATUS.md) | 종료된 검토·결재·지급 절차의 역사 기록 |
| [HTML 매뉴얼](docs/manual.html) | 브라우저로 읽는 운영·개발 안내 |
