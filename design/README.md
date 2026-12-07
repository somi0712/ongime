# 온김에 UX 문서

유저 플로우, 정보 구조, 와이어프레임입니다. 와이어프레임의 화면은 Figma 시안 프레임을 그대로 내보낸 이미지입니다. 가게 이름은 상인 동의 전이라 가상 점포로 표시했고, 시각과 분은 시연 가정(14:00 출발)입니다. 지연·혼잡은 반영하지 않았고 탑승을 보장하지 않습니다.

| 파일 | 내용 |
| --- | --- |
| [01_User_Flow.png](01_User_Flow.png) | 코스 찾기 · 가게 메모 · 코스 공유 흐름과 갈림길 |
| [02_Information_Architecture.png](02_Information_Architecture.png) | 하단 탭 3개 · 공유 링크 진입 · 데이터와 저장 위치 |
| [03_와이어프레임_01.png](03_와이어프레임_01.png) · [02](03_와이어프레임_02.png) | 화면별 와이어프레임과 설명 |
| [03_와이어프레임_전체.png](03_와이어프레임_전체.png) | 9개 화면 한 장 |
| [온김에_UX_2026-12-08.pdf](온김에_UX_2026-12-08.pdf) | 위 문서를 한 권으로 |
| [screens/](screens/) · [screen_inventory.json](screen_inventory.json) | 화면별 PNG와 화면 목록 (Figma 노드 ID 포함) |
| [figma/](figma/) | Figma에서 2x로 내보낸 화면 원본 |

`_미리보기.png`는 1600px로 줄인 사본입니다. Figma 시안을 고치면 해당 프레임을 다시 내보내 `figma/<화면 ID>.png`를 덮어쓰고, 설명·흐름·구조를 바꾸려면 [generate.py](generate.py)를 고친 뒤 `python generate.py`로 다시 만듭니다 (Pillow, fontTools, Windows의 Noto Sans KR 필요).

고해상도 시안: https://www.figma.com/design/EBCojEUgxffs00hlC9YRJB

![User Flow](01_User_Flow_미리보기.png)
![Information Architecture](02_Information_Architecture_미리보기.png)
![와이어프레임 전체](03_와이어프레임_전체_미리보기.png)
