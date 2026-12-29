# Builds bestpicki/index.html and stay/index.html. Add items to PAGES (newest first), run: python3 build.py
# Thumbnail from a video frame (3:4, keeps the burned-in caption so it looks like the video):
#   ffmpeg -ss <sec> -i <video.mp4> -frames:v 1 -vf "crop=iw:iw*4/3,scale=360:480" -q:v 3 bestpicki/img/<slug>.jpg
import hashlib, html, re, pathlib

DISCLOSE = {
    "coupang": "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.",
    "naver": "이 포스팅은 네이버 쇼핑 커넥트 활동의 일환으로, 판매 발생 시 수수료를 제공받습니다.",
    "toss": "이 포스팅은 토스쇼핑 쉐어링크 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.",
    "mrt": "이 포스팅은 마이리얼트립 마케팅 파트너 활동의 일환으로, 이에 따른 수수료를 제공받습니다.",
    "agoda": "세시간전 크리에이터 활동을 통해 수익이 발생하는 링크가 포함되어 있습니다. 해당 링크를 통해 상품을 구매할 경우 수수료가 지급됩니다.",
}
SHOP = {"coupang": "쿠팡", "naver": "네이버", "toss": "토스쇼핑", "mrt": "마이리얼트립", "agoda": "아고다"}

PAGES = {
    "bestpicki": {
        "kind": "shop",
        "title": "베스트피키", "tag": "생활 꿀템",
        "handle": "@bestpicki",
        "bio": "영상 속 그 제품, 여기 다 모아뒀어요.",
        "empty": ("첫 꿀템은 11월 12일 저녁에 올라와요.", ""),
        # item: dict(name, note, date "11.12", thumb "img/x.jpg", links=[(shop, url)])
        "items": [
            dict(name="카르닉 체인 아이젠 23P S 레드", date="12.29", thumb="img/cleat1222.jpg",
                 note="등산화에 씌우는 체인 아이젠이에요. 앞코부터 걸고 고무를 뒤꿈치까지 당긴 뒤 발등에서 밴드를 감아 고정해요. 화면 속 23P S 레드(230~245mm)는 12월 29일 기준 29,900원이고 배송비는 무료예요.",
                 links=[("naver", "https://naver.me/GWWDXhmP")]),
            dict(name="오프더프라임 와이드형 앞유리 덮개", date="12.28", thumb="img/cover1222.jpg",
                 note="차를 세워 두고 앞유리에 펼치는 덮개예요. 양옆 주머니로 사이드미러를 덮고, 아래 고리는 휠에 걸어요. 와이드형 1장은 12월 28일 기준 11,500원이고 배송비는 3,000원이에요.",
                 links=[("naver", "https://naver.me/IIDX8o8Z")]),
            dict(name="와룡물산 투명 창문 단열필름 5m", date="12.20", thumb="img/film1216.jpg",
                 note="물을 뿌린 유리에 붙이고 시공용 밀대로 물기를 빼는 투명 단열필름이에요. 투명 5m는 12월 16일 기준 36,800원에 무료배송이에요.",
                 links=[("naver", "https://naver.me/FUivbMJ7")]),
            dict(name="순수백과 편백수 스프레이 500mL+70mL", date="12.19", thumb="img/spray1216.jpg",
                 note="옷이나 패브릭 소파에 뿌리는 편백수 스프레이예요. 500mL와 70mL 각 한 병이 든 세트는 12월 16일 기준 24,800원이고 한 세트 배송비는 3,000원이에요.",
                 links=[("naver", "https://naver.me/5t7wRNxs")]),
            dict(name="생활탐구 자석 접이식 수건 건조대 L", date="12.17", thumb="img/rack1214.jpg",
                 note="세탁기 옆면에 자석이 붙는지 먼저 확인하세요. 수건을 걷은 뒤에는 건조대를 접어 둘 수 있어요. 12월 17일 기준 화이트 L은 19,800원이고 배송비는 3,000원이에요.",
                 links=[("naver", "https://naver.me/Gmp29bSD")]),
            dict(name="브뤼크 부피순삭 이불 압축파우치", date="12.16", thumb="img/pouch1214.jpg",
                 note="이불을 넣고 위쪽 지퍼로 입구를 닫은 뒤 옆의 압축용 지퍼를 잠가 부피를 줄여요. 12월 14일 확인 기준 베이지 60 × 50cm 두 장에 25,700원이고 무료배송이에요.",
                 links=[("naver", "https://naver.me/GP2ZBF2G")]),
            dict(name="티나인랩 TN-3000 보풀제거기", date="12.15", thumb="img/lint1214.jpg",
                 note="니트를 편 상태에서 기기를 가볍게 밀고, 보풀이 찬 통은 빼서 비워요. 12월 15일 기준 판매가는 39,800원이에요. 제주와 섬 지역을 제외하면 무료배송이에요.",
                 links=[("naver", "https://naver.me/G6RTiy9h")]),
            dict(name="솔리드 미니 온풍기", date="12.13", thumb="img/heater.jpg",
                 note="발 가까이에 두고 쓰는 미니 온풍기예요. 손잡이가 있어 들고 옮길 수 있고, 다이얼로 송풍·온풍·열풍을 골라요. 색은 화이트·옐로우·그린 중에 옵션에서 고르고, 가격은 41,900원에 무료배송이에요. 전기 제품이니 사용 설명서를 먼저 확인해 주세요.",
                 links=[("naver", "https://naver.me/GcApJDq5")]),
            dict(name="산토초이 난방텐트", date="12.12", thumb="img/tent.jpg",
                 note="침대 위에 씌워 쓰는 난방텐트예요. 영상 속 1~2인용은 24,800원이고, 큰 사이즈는 추가금이 붙어요. 배송비는 3,000원이에요.",
                 links=[("naver", "https://naver.me/GM3rKIo8")]),
            dict(name="히트키퍼 현관 문풍지", date="12.9", thumb="img/heatkeeper-door.jpg",
                 note="현관문 테두리나 아래쪽에 잘라 붙이는 폼 문풍지예요. 영상 속 20m 한 롤은 22,900원이고 배송비는 무료예요.",
                 links=[("naver", "https://naver.me/GFs5K5mI")]),
            dict(name="후드 바라클라바", date="12.8", thumb="img/bala.jpg",
                 note="머리부터 목까지 한 번에 덮는 후드형 바라클라바예요. 영상에 나온 색은 폴라후드 기모 블랙이에요. 가격은 1만 원대고, 배송비는 무료예요.",
                 links=[("naver", "https://naver.me/5Vxk5rKO")]),
            dict(name="뚱오리 실리콘 무드등", date="12.6", thumb="img/sil.jpg",
                 note="오리 부리가 버튼인 실리콘 무드등이에요. 짧게 누르면 켜지고, 길게 누르면 밝기가 바뀌고, 두 번 누르면 15분 뒤에 꺼져요. 어댑터(+2,500원)는 선택 옵션이고, 배송비 3,000원은 따로 붙어요.",
                 links=[("naver", "https://naver.me/5zU9oRMx")]),
            dict(name="군용 핫팩 160g 60개", date="12.3", thumb="img/hotpack.jpg",
                 note="160g짜리 큼직한 군용 핫팩 60개 묶음이에요. 60개에 4만 원대라 한 개에 600원대예요. 옵션에서 수량을 60개로 골라야 영상 속 묶음이에요. 사용 시간은 상품 상세에서 확인하고, 배송비 3,500원은 따로 붙어요.",
                 links=[("naver", "https://naver.me/xG0QiRB4")]),
            dict(name="꽃뚱오리 무드등", date="12.2", thumb="img/duck.jpg",
                 note="머리에 데이지 꽃을 단 오리 무드등이에요. 몸통을 꾹 누르면 켜지고, 누를 때마다 밝기가 바뀌어요. 옵션이 여러 개라 '01. 꽃뚱오리'로 골라야 영상 속 오리예요. 배송비는 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/551FyJE6")]),
            dict(name="LP 인덕션 매트", date="12.1", thumb="img/mat.jpg",
                 note="인덕션 위에 깔고 냄비를 올려 쓰는 LP 모양 실리콘 매트예요. 크기는 옵션에서 20cm·24cm 중에 골라 주세요. 배송비 3,000원은 따로 붙어요.",
                 links=[("naver", "https://naver.me/G7NmDz9P")]),
            dict(name="오르골 스노우볼 랜턴", date="11.29", thumb="img/snow.jpg",
                 note="불을 켜면 랜턴 안에서 눈이 날리고 오르골이 울려요. 영상 속 트리 디자인은 옵션(타입·종류)에서 확인하고 골라 주세요. 배송비 3,000원은 따로 붙어요.",
                 links=[("naver", "https://naver.me/F6QXiKPZ")]),
            dict(name="전기 방석", date="11.27", thumb="img/seat.jpg",
                 note="의자에 끈으로 묶어 쓰는 등받이 일체형 전기 방석이에요. 전원을 연결해서 쓰고, 옵션에서 색(다크핑크 등)과 온열 옵션(스마트 디지털 듀얼 타이머 온열)을 꼭 골라 주세요. 해외직배송이라 배송은 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/GkINC6Wu")]),
            dict(name="글라스 LED 캔들", date="11.25", thumb="img/candle.jpg",
                 note="유리 통 안에서 불꽃이 촛불처럼 흔들리는 건전지식 LED 캔들이에요. 불 붙일 일이 없어서 연말 식탁에 올려 두기 편해요. 건전지(AAA)는 따로 필요하고, 색과 크기는 상품 상세에서 골라 주세요.",
                 links=[("naver", "https://naver.me/5QsgYvJK")]),
            dict(name="핸디 스팀다리미", date="11.24", thumb="img/steam.jpg",
                 note="물을 채우고 전원을 켜면 스팀이 나오는 접이식 핸디 스팀다리미예요. 옷걸이에 건 채로 주름을 펴고, 손잡이를 접어 여행 가방에 넣어요. 영상 속 분홍색과 달리 판매 상품은 색이 다를 수 있으니 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/G3vcjyA5")]),
            dict(name="전동 와인 오프너", date="11.23", thumb="img/wine.jpg",
                 note="병 위에 올리고 버튼만 누르면 코르크가 올라오는 충전식 와인 오프너예요. 영상 속 색(버건디·블랙)과 달리 판매 상품은 실버예요. 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/G5kMejbG")]),
            dict(name="전기 도시락", date="11.22", thumb="img/lunch.jpg",
                 note="밥과 반찬을 칸에 담고 전원을 연결하면 점심시간에 데워 먹을 수 있는 도시락이에요. 영상 속 색과 구성은 상품과 다를 수 있으니 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/xdM6xL5o")]),
            dict(name="USB 발열 슬리퍼", date="11.21", thumb="img/slip.jpg",
                 note="책상 밑에서 발 시릴 때 선을 연결해 신는 발열 슬리퍼예요. 영상 속 색과 구성은 상품과 다를 수 있으니 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/FAAUEld7")]),
            dict(name="크리스마스 커튼 전구 3m", date="11.20", thumb="img/curtain.jpg",
                 note="창문 커튼봉에 걸어 두는 3m 줄조명이에요. 영상 속 불빛 모드와 구성은 상품과 다를 수 있으니 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/G0ptsLOY")]),
            dict(name="가온 앞유리 성에방지 커버 SB101", date="11.19", thumb="img/car.jpg",
                 note="자기 전에 앞유리에 덮어 두고 아침에 걷어내면 성에 긁을 일이 없어요. 영상 속 상품과 구성이 조금 다를 수 있으니 상품 상세에서 확인해 주세요.",
                 links=[("naver", "https://naver.me/FBMTxHPE")]),
            dict(name="라슈에뜨 자석 키친타올 홀더 (냉장고 선반)", date="11.17", thumb="img/tissue.jpg",
                 note="냉장고 옆면에 자석으로 붙이는 홀더예요. 둘로 나뉘어서 폭을 맞춰 붙이면 키친타월 롤과 물티슈가 올라가요.",
                 links=[("naver", "https://naver.me/5AuvVRlT")]),
            dict(name="마운틴하이커 분리형 양손 손난로", date="11.16", thumb="img/warmer.jpg",
                 note="충전해서 쓰는 손난로예요. 가운데를 당기면 둘로 나뉘고, 자석으로 다시 붙어요.",
                 links=[("naver", "https://naver.me/FuNbgW0r")]),
            dict(name="꿀템공장 끼우는 문풍지 (문 하단 바람막이)", date="11.14", thumb="img/door.jpg",
                 note="문 아래에 끼우는 양면 바람막이예요. 접착제 없이 끼워서 떼기도 쉬워요.",
                 links=[("naver", "https://naver.me/GvWPy9Sf")]),
            dict(name="스코라 물흡수 테이프 (결로 방지)", date="11.13", thumb="img/dew.jpg",
                 note="창문 유리 아래쪽에 붙이면 흘러내린 물을 머금어요. 영상 속 무늬와 판매 상품(흰색) 디자인은 달라요.",
                 links=[("naver", "https://naver.me/539dIXgV")]),
            dict(name="밀스턴 북극 방풍비닐 1.8×1.8m", date="11.12", thumb="img/vinyl.jpg",
                 note="창틀에 벨크로로 붙였다 뗐다 하는 외풍 차단 비닐이에요.",
                 links=[("naver", "https://naver.me/xk9E8OKz")]),
        ],
    },
    "stay": {
        "kind": "stay",
        "title": "스테이피키", "tag": "숙소 골라드림",
        "handle": "@stay.picki",
        "bio": "영상 속 그 숙소, 가격은 여기서 비교해 보세요.",
        "empty": ("곧 첫 숙소가 올라와요.", ""),
        # item: dict(name, region, note, date, thumb, links=[(shop, url, label)])
        "items": [
            dict(name="정동진 썬크루즈 일출 하프오션뷰 더블", region="강원 강릉", date="11월",
                 note="같은 객실이 12/25(금) 50만원대, 12/27(일) 18만원대로 날짜마다 달라요(11/26 아고다 확인, 세금·봉사료 별도). 날짜를 넣어 비교해 보세요.",
                 thumb="img/jeongdongjin.jpg",
                 links=[("agoda", "https://3ha.in/r/960289", "크리스마스 연휴 날짜별 가격 보기")]),
            dict(name="신라스테이 해운대 오션뷰 객실", region="부산 해운대", date="11월",
                 note="이름 끝에 '오션뷰'가 붙은 객실을 골라 보세요. 날짜를 넣으면 가격이 나와요.",
                 thumb="img/shilla-haeundae.jpg",
                 links=[("agoda", "https://3ha.in/r/911323", "오션뷰 객실 보기")]),
            dict(name="양양 클리프비치 리조트&풀빌라", region="강원 양양", date="11월",
                 note="전 객실 오션뷰, 빌라동 온수 자쿠지. 객실·전망은 배정에 따라 달라요.",
                 thumb="img/cliffbeach.jpg",
                 links=[("coupang", "https://link.coupang.com/a/iyP6tjRoPc", "공구가 · 11/15까지"),
                        ("mrt", "https://myrealt.rip/10TdD5c", "11/15 이후 날짜는 여기서 비교")]),
        ],
    },
}

e = html.escape
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link rel="stylesheet" href="https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-dynamic-subset.min.css">')

BASE = """
*{box-sizing:border-box}html{color-scheme:light;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Pretendard Variable",Pretendard,"Apple SD Gothic Neo",sans-serif;
line-height:1.55;letter-spacing:-.01em;word-break:keep-all}
img{display:block;max-width:100%;height:auto}a{color:inherit}
main{max-width:480px;margin:0 auto;padding-bottom:56px}
.hero{position:relative;aspect-ratio:3/2;overflow:hidden;background:var(--paper)}
.hero>img.art{position:absolute;top:0;left:20%;width:100%;height:100%;object-fit:cover;-webkit-mask-image:linear-gradient(90deg,transparent,#000 14%);mask-image:linear-gradient(90deg,transparent,#000 14%)}
.mast{position:absolute;left:20px;top:22px;max-width:48%}
.mast img{width:52px;height:52px;border-radius:50%;margin-bottom:10px}
.mast h1{margin:0;line-height:1}.mast .tag{display:block;margin-top:6px;font-size:14px;font-weight:600;color:var(--sub)}
.intro{padding:18px 20px 0}.intro .handle{font-size:13px;color:var(--sub);font-weight:600}
.intro p{margin:2px 0 0;font-size:16px;font-weight:600}
.ad{margin:14px 20px 0;font-size:11.5px;line-height:1.5;color:var(--sub)}
.ad b{display:inline-block;margin-right:6px;padding:0 6px;border:1.5px solid currentColor;border-radius:4px;font-size:11px;color:var(--ink)}
.ad div{margin-top:2px}
.empty{margin:36px 20px 0;padding:22px 0;border-top:2px dashed var(--line);border-bottom:2px dashed var(--line)}
.empty strong{display:block;font-size:17px}.empty span{display:block;margin-top:4px;font-size:14px;color:var(--sub)}
footer{margin:40px 20px 0;font-size:12px;color:var(--sub)}
a:focus-visible{outline:3px solid var(--ink);outline-offset:3px}
@media (prefers-reduced-motion:no-preference){
.rise{animation:rise .7s cubic-bezier(.22,1,.36,1) both}.rise:nth-child(2){animation-delay:.06s}.rise:nth-child(3){animation-delay:.12s}
@keyframes rise{from{opacity:0;transform:translateY(10px)}}}
"""

SHOP_CSS = """
:root{--paper:#FDF2E1;--ink:oklch(24% .012 70);--sub:oklch(46% .03 75);--line:oklch(86% .04 90);
--sun:oklch(85% .16 85);--sun-deep:oklch(76% .16 78)}
.mast h1{font-family:"Gasoek One",sans-serif;font-weight:400;font-size:36px;letter-spacing:-.02em}
.feat .tagd{background:var(--ink);color:var(--sun)}.feat .tagd::before{background:var(--sun)}
.tagd{position:relative;display:inline-block;padding:2px 10px 2px 18px;background:var(--sun);color:var(--ink);
font-size:12px;font-weight:800;font-variant-numeric:tabular-nums;border-radius:3px 4px 4px 3px;
clip-path:polygon(8px 0,100% 0,100% 100%,8px 100%,0 50%)}
.tagd::before{content:"";position:absolute;left:8px;top:50%;width:5px;height:5px;margin-top:-2.5px;border-radius:50%;background:var(--paper)}
.feat{display:grid;grid-template-columns:38% 1fr;gap:16px;align-items:end;margin:26px 0 0;padding:20px;background:var(--sun);text-decoration:none}
.feat img{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:6px;transform:rotate(-1.5deg);box-shadow:0 1px 0 var(--sun-deep),0 10px 24px -14px oklch(30% .05 70/.6)}
.feat .k{font-size:12px;font-weight:800;letter-spacing:.04em}
.feat h2{margin:6px 0 6px;font-size:22px;line-height:1.25}
.feat p{margin:0 0 14px;font-size:14px}
.buy{display:inline-block;padding:9px 14px;background:var(--ink);color:var(--sun);font-weight:800;font-size:14px;border-radius:999px}
.cshop{display:block;margin:22px 20px 0;padding:16px 18px;background:var(--ink);color:var(--sun);border-radius:12px;text-decoration:none;font-weight:800;font-size:17px}
.cshop span{display:block;margin-top:2px;font-size:13px;font-weight:600;color:var(--paper)}
.feat:active .buy,.row:active{opacity:.85}
.more{margin:30px 20px 4px;font-size:13px;font-weight:800;color:var(--sub)}
.row{display:grid;grid-template-columns:66px 1fr auto;gap:14px;align-items:center;margin:0 20px;padding:14px 0;
border-bottom:2px dashed var(--line);text-decoration:none}
.row img{width:66px;aspect-ratio:3/4;object-fit:cover;border-radius:4px}
.row h3{margin:4px 0 0;font-size:16px;line-height:1.3}.row p{margin:2px 0 0;font-size:13px;color:var(--sub);
display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}
.row .go{font-size:13px;font-weight:800;white-space:nowrap}
.find{display:block;width:calc(100% - 40px);margin:18px 20px 0;padding:11px 14px;border:2px solid var(--line);border-radius:10px;
background:transparent;font:inherit;font-size:15px;color:var(--ink)}
.find:focus{outline:none;border-color:var(--ink)}
"""

STAY_CSS = """
:root{--paper:#FBEEDD;--ink:oklch(26% .035 245);--sub:oklch(47% .03 220);--line:oklch(87% .025 80);--sea:oklch(64% .1 195)}
.mast h1{font-family:"Hahmlet",serif;font-weight:700;font-size:38px;letter-spacing:-.03em}
.stay{margin:30px 20px 0}
.stay .ph{position:relative}
.stay .ph img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:2px}
.stay .no{position:absolute;left:-1px;top:14px;padding:3px 10px 3px 9px;background:var(--paper);font-family:"Hahmlet",serif;font-size:13px;font-weight:600}
.stay .meta,.srow .meta{font-size:12.5px;font-weight:700;color:var(--sea);letter-spacing:.02em}.stay .meta{margin-top:14px}
.stay h2{margin:2px 0 6px;font-family:"Hahmlet",serif;font-size:24px;font-weight:600;line-height:1.25;letter-spacing:-.03em}
.stay p{margin:0;font-size:14.5px;color:var(--sub)}
.stay ul,.srow ul{list-style:none;margin:16px 0 0;padding:0;border-top:1px solid var(--ink)}
.stay li a,.srow li a{display:flex;justify-content:space-between;gap:12px;align-items:baseline;padding:13px 0;border-bottom:1px solid var(--line);text-decoration:none}
.stay li b,.srow li b{font-size:16px}.stay li span,.srow li span{font-size:13px;color:var(--sub);text-align:right}
.stay li a:active,.srow li a:active{background:oklch(94% .02 195)}
.more{margin:34px 20px 4px;font-family:"Hahmlet",serif;font-size:15px;font-weight:600}
.srow{margin:0 20px;border-bottom:1px solid var(--line)}
.srow summary{display:grid;grid-template-columns:64px 1fr auto;gap:14px;align-items:center;padding:12px 0;cursor:pointer;list-style:none}
.srow summary::-webkit-details-marker{display:none}
.srow summary img{width:64px;aspect-ratio:1;object-fit:cover;border-radius:2px}
.srow h3{margin:1px 0 0;font-family:"Hahmlet",serif;font-size:17px;font-weight:600;line-height:1.3}
.srow .pm{font-size:20px;line-height:1;color:var(--sub);transition:transform .3s cubic-bezier(.22,1,.36,1)}
.srow[open] .pm{transform:rotate(45deg)}
.srow ul{margin:0 0 14px}.srow li:last-child a{border-bottom:0}
.find{display:block;width:calc(100% - 40px);margin:14px 20px 4px;padding:11px 14px;border:1.5px solid var(--line);border-radius:2px;
background:transparent;font:inherit;font-size:15px;color:var(--ink)}
.find:focus{outline:none;border-color:var(--ink)}
"""


def ad_block(items):
    used = sorted({l[0] for it in items for l in it["links"]})
    if not used:
        return ""
    return ('<div class="ad"><b>광고</b>아래 링크로 구매하면 수수료를 받아요.'
            + "".join(f"<div>{e(DISCLOSE[s])}</div>" for s in used) + "</div>")


def empty(p):
    a, b = p["empty"]
    return f'<div class="empty"><strong>{e(a)}</strong>{f"<span>{e(b)}</span>" if b else ""}</div>'


def shop_body(p):
    its = p["items"]
    if not its:
        return empty(p)
    f, rest = its[0], its[1:]
    s, u = f["links"][0]
    out = (f'<a class="feat rise" href="{e(u)}" rel="sponsored noopener" target="_blank">'
           f'<img src="{e(f["thumb"])}" alt="" width="360" height="480">'
           f'<div><span class="tagd">{e(f["date"])} 영상</span><div class="k" style="margin-top:12px">가장 최근 영상</div>'
           f'<h2>{e(f["name"])}</h2><p>{e(f["note"])}</p><span class="buy">{SHOP[s]}에서 보기</span></div></a>')
    if rest:
        out += '<div class="more">지난 영상 꿀템</div>'
        if len(its) >= 12:  # ponytail: plain substring filter; add categories when the list gets long enough to need them
            out += ('<input class="find" type="search" placeholder="물건 이름이나 날짜(11.12)로 찾기" aria-label="꿀템 찾기" '
                    'oninput="var q=this.value.trim();document.querySelectorAll(\'.row\').forEach(function(r){r.hidden=q&&r.dataset.k.indexOf(q)<0})">')
        for it in rest:
            s, u = it["links"][0]
            out += (f'<a class="row" data-k="{e(it["name"] + " " + it["date"])}" href="{e(u)}" rel="sponsored noopener" target="_blank">'
                    f'<img src="{e(it["thumb"])}" alt="" width="66" height="88" loading="lazy">'
                    f'<div><span class="tagd">{e(it["date"])}</span><h3>{e(it["name"])}</h3><p>{e(it["note"])}</p></div>'
                    f'<span class="go">{SHOP[s]} →</span></a>')
    return out


def stay_links(it):
    return "".join(f'<li><a href="{e(u)}" rel="sponsored noopener" target="_blank"><b>{SHOP[s]}</b><span>{e(lab)} →</span></a></li>'
                   for s, u, lab in it["links"])


def stay_body(p):
    its = p["items"]
    if not its:
        return empty(p)
    f, rest = its[0], its[1:]
    out = (f'<section class="stay rise"><div class="ph"><img src="{e(f["thumb"])}" alt="{e(f["name"])}" width="576" height="576">'
           f'<span class="no">No. {len(its):02d}</span></div>'
           f'<div class="meta">{e(f["region"])} · {e(f["date"])} 영상</div><h2>{e(f["name"])}</h2><p>{e(f["note"])}</p>'
           f'<ul>{stay_links(f)}</ul></section>')
    if rest:
        # older stays fold into one-line rows; tap opens the shop links
        out += '<div class="more">지난 숙소</div>'
        if len(its) >= 12:
            out += ('<input class="find" type="search" placeholder="지역이나 숙소 이름으로 찾기" aria-label="숙소 찾기" '
                    'oninput="var q=this.value.trim();document.querySelectorAll(\'.srow\').forEach(function(r){r.hidden=q&&r.dataset.k.indexOf(q)<0})">')
        for n, it in enumerate(rest, 2):
            out += (f'<details class="srow" data-k="{e(it["name"] + " " + it["region"])}"><summary>'
                    f'<img src="{e(it["thumb"])}" alt="" width="64" height="64" loading="lazy">'
                    f'<div><div class="meta">No. {len(its) - n + 1:02d} · {e(it["region"])}</div><h3>{e(it["name"])}</h3></div>'
                    f'<span class="pm" aria-hidden="true">+</span></summary><ul>{stay_links(it)}</ul></details>')
    return out


CSHOP = ('<a class="cshop rise" href="https://cshop.naver.com/bestpicki" rel="sponsored noopener" target="_blank">'
         '베스트피키 크리에이터샵 →<span>영상 속 상품을 컬렉션으로 한곳에 모아 뒀어요</span></a>')


def page(key, p):
    shop = p["kind"] == "shop"
    gfont = "Gasoek+One" if shop else "Hahmlet:wght@600;700"
    css = BASE + (SHOP_CSS if shop else STAY_CSS)
    body = shop_body(p) if shop else stay_body(p)
    items = p["items"] if shop else [dict(links=[(s, u) for s, u, _ in it["links"]]) for it in p["items"]]
    note = "판매처마다 모양·가격이 조금씩 달라요. 구매 전에 상세를 꼭 확인하세요." if shop else "가격·객실은 날짜마다 달라요. 예약 전에 조건을 꼭 확인하세요."
    return f"""<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="{'#FDF2E1' if shop else '#FBEEDD'}">
<title>{e(p["title"])} | {e(p["tag"])}</title><meta name="robots" content="noindex">
<link rel="icon" href="logo.png">{FONTS}<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={gfont}&display=swap">
<style>{css}</style></head>
<body><main>
<header class="hero"><img class="art" src="hero.jpg" alt="" width="1200" height="800">
<div class="mast rise"><img src="logo.png" alt=""><h1>{e(p["title"])}</h1><span class="tag">{e(p["tag"])}</span></div></header>
<div class="intro"><div class="handle">{e(p["handle"])}</div><p>{e(p["bio"])}</p></div>
{ad_block(items)}
{CSHOP if shop else ""}
{body}
<footer>{note}<br>{e(p["handle"])}</footer>
</main></body></html>
"""


def build(root, pages):
    for k, p in pages.items():
        (root / k).mkdir(parents=True, exist_ok=True)
        d = root / k
        # file-hash query so phones never show a stale image after it is replaced
        bust = lambda m: f'{m[1]}="{m[2]}?v={hashlib.md5((d / m[2]).read_bytes()).hexdigest()[:8]}"' if (d / m[2]).is_file() else m[0]
        (d / "index.html").write_text(re.sub(r'(src|href)="([^":?#]+\.(?:jpg|png))"', bust, page(k, p)), encoding="utf-8")


if __name__ == "__main__":
    root = pathlib.Path(__file__).parent
    build(root, PAGES)
    (root / "index.html").write_text('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex"><title>picki</title>'
        '<p><a href="bestpicki/">베스트피키</a> · <a href="stay/">스테이피키</a></p>', encoding="utf-8")
    print("built", list(PAGES))
