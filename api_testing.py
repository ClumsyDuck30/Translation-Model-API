import requests
import json

BASE_URL = "http://127.0.0.1:8000"


def test_get_root():
    print("1. Check Endpoint GET / (System information):")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status Code: {response.status_code}")

        print("Response:")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))
    except requests.exceptions.ConnectionError:
        print("Error: Can not connect. Make sure you have the FastAPI server running!")
    print("*" * 50)


def test_get_health():
    print("2. Check Endpoint GET /health (Active status):")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print("Response:")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
    print("*" * 50)


def test_post_predict():
    print("3. Check Endpoint POST /predict (Machine translation):")
    url = f"{BASE_URL}/predict"

    inputs = [
        {
            "text": "I know a few different kinds of flowers, like roses, orchids, and sunflowers."
        },
        {"text": "Last year, I planted some roses and marigolds in our garden"},
    ]
    for index, text in enumerate(inputs, 1):
        print(f"\n--- Test input {index} ---")
        try:
            res_predict = requests.post(f"{BASE_URL}/predict", json=text)
            print(f"Status Code: {res_predict.status_code}")
            print(json.dumps(res_predict.json(), indent=4, ensure_ascii=False))

        except Exception as e:
            print(f"Error: {e}")
    print("*" * 50)


def test_post_predict_empty_error():
    print("4. Error Catching Test: Send empty data to POST /predict:")
    url = f"{BASE_URL}/predict"
    payload = {"text": "   "}

    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code} (Expect: 400 Bad Request)")
        print("Response:")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 50)


def test_post_predict_detect_language_error():
    print("4. Error Catching Test: Send Vietnamese data to POST /predict:")
    url = f"{BASE_URL}/predict"
    payload = {"text": "Tôi không muốn học code."}

    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code} (Expect: 400 Bad Request)")
        print("Response:")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 50)


def test_post_predict_long_text_error():
    print("4. Error Catching Test: Send too long text to POST /predict:")
    url = f"{BASE_URL}/predict"
    with open("long_text.txt", "r", encoding="utf-8") as file:
        text = file.read()
    payload = {"text": text}

    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code} (Expect: 422 Validation Error)")
        print("Response:")
        print(json.dumps(response.json(), indent=4, ensure_ascii=False))
    except Exception as e:
        print(f"Error: {e}")
    print("-" * 50)


if __name__ == "__main__":
    print("Start testing API...\n" + "=" * 50)
    test_get_root()
    test_get_health()
    test_post_predict()
    test_post_predict_empty_error()
    test_post_predict_detect_language_error()
    test_post_predict_long_text_error()

    print("Complete testing!")
