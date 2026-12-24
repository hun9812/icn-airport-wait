import httpx

T1_URL = "https://apis.data.go.kr/B551177/statusOfDepartureCongestion/getDepartureCongestion"

class ApiError(Exception):
    """abnormal API error"""


class IncheonApiSource:

    def __init__(self, url: str, service_key: str, client: httpx.Client) -> None:
        self._url = url
        self._service_key = service_key
        self._client = client

    def fetch(self) -> bytes:
        response = self._client.get(
            self._url,
            params={
                "serviceKey": self._service_key,
                "type": "json",
                "numOfRows": 200,
                "pageNo": 1,
            },
        )
        if response.status_code != 200:
            raise ApiError(f"상태 코드 {response.status_code}")

        header = response.json().get("response", {}).get("header", {})
        if header.get("resultCode") != "00":
            raise ApiError(f"결과 코드 {header.get('resultCode')}")

        return response.content
