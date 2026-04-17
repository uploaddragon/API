import os
import requests
from datetime import datetime
from dotenv import load_dotenv

# 1. 환경 변수 및 사전 설정
load_dotenv()

# 주요 지역명과 기상청 행정구역 코드 매핑 (10자리)
# 필요 시 구체적인 구 단위 코드를 추가할 수 있습니다.
AREA_CODES = {
    "서울": "1100000000",
    "부산": "2600000000",
    "대구": "2700000000",
    "인천": "2800000000",
    "광주": "2900000000",
    "대전": "3000000000",
    "울산": "3100000000",
    "세종": "3611000000",
    "경기": "4100000000",
    "강원": "5100000000",
    "충북": "4300000000",
    "충남": "4400000000",
    "전북": "4500000000",
    "전남": "4600000000",
    "경북": "4700000000",
    "경남": "4800000000",
    "제주": "5000000000",
    "대연동": "2641060000" # 테스트용 구체적 동네
}

def get_uv_by_city_name():
    # .env에서 API 키 가져오기
    service_key = os.getenv('UV_API_KEY')
    
    if not service_key:
        print("❌ 에러: .env 파일에 UV_API_KEY가 설정되지 않았습니다.")
        return

    # 2. 사용자 입력 단계
    print("\n" + "="*50)
    print("☀️  스마트 썬케어 지역 검색 서비스")
    print("="*50)
    city_name = input("📍 조회하고 싶은 지역명을 입력하세요 (예: 서울, 부산, 대연동): ").strip()

    # 3. 지역명 -> 코드 변환
    area_no = AREA_CODES.get(city_name)
    
    if not area_no:
        print(f"\n⚠️  '{city_name}'은(는) 아직 등록되지 않은 지역입니다.")
        print("지원 지역: " + ", ".join(AREA_CODES.keys()))
        return

    # 4. 시간 및 API 설정
    now = datetime.now()
    current_time = now.strftime("%Y%m%d%H")
    url = "http://apis.data.go.kr/1360000/LivingWthrIdxServiceV4/getUVIdxV4"
    
    params = {
        'serviceKey': service_key,
        'dataType': 'JSON',
        'areaNo': area_no,
        'time': current_time
    }

    try:
        response = requests.get(url, params=params)
        res_data = response.json()
        header = res_data.get('response', {}).get('header', {})
        
        if header.get('resultCode') == '00':
            items = res_data['response']['body']['items']['item']
            if items:
                uv_val = int(items[0]['h0'])
                
                print(f"\n✅ 조회 성공!")
                print(f"📍 위치: {city_name} (코드: {area_no})")
                print(f"⏰ 일시: {now.strftime('%Y-%m-%d %H:%M')}")
                print(f"☀️ 실시간 자외선 지수: {uv_val}")
                print("-" * 50)

                # 5. 행동 가이드 출력 로직
                print("[🛡️ 맞춤형 썬케어 가이드]")
                if uv_val <= 2:
                    msg = "단계: 낮음\n👉 가이드: 실외 활동 시 선글라스 착용 권장. 기초적인 썬케어로 충분함."
                elif uv_val <= 5:
                    msg = "단계: 보통\n👉 가이드: [썬크림 1차 도포] 노출되는 피부에 골고루 바르세요."
                elif uv_val <= 7:
                    msg = "단계: 높음\n👉 가이드: [양 조절] 권장량(검지 한 마디)만큼 도포. 2~3시간마다 덧바름 필수."
                elif uv_val <= 10:
                    msg = "단계: 매우 높음\n👉 가이드: [차단 강화] 썬크림 + 모자/양산 사용. 오전 10시~오후 4시 외출 자제."
                else:
                    msg = "단계: 위험\n👉 가이드: [최고 단계] 실내에 머무르세요. 긴 소매 옷과 강력한 워터프루프 권장."
                
                print(f"{msg}\n")
            else:
                print("\nℹ️ 해당 지역의 실시간 데이터가 아직 업데이트되지 않았습니다.")
        else:
            print(f"\n❌ API 오류: {header.get('resultMsg', '알 수 없는 에러')}")

    except Exception as e:
        print(f"\n❗ 연결 오류 발생: {e}")

if __name__ == "__main__":
    get_uv_by_city_name()