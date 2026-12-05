import sys
import json
import urllib.request
import urllib.error
import time

def main():
    if len(sys.argv) < 2:
        print("Usage: python agent_demo.py <API_KEY>")
        sys.exit(1)

    api_key = sys.argv[1]
    base_url = "http://localhost:8000/api"

    payloads = [
        {"action_type": "web.browse", "summary": "Check flight prices", "amount": None, "target": "travel.example.com"},
        {"action_type": "payment.spend", "summary": "Book a hotel room", "amount": 150.00, "target": "hotel.example.com"},
        {"action_type": "payment.spend", "summary": "Buy expensive gear", "amount": 950.00, "target": "store.example.com"},
        {"action_type": "file.delete", "summary": "Cleanup temp files", "amount": None, "target": "Temp"},
        {"action_type": "email.send", "summary": "Send status update to client", "amount": None, "target": "client@example.com"}
    ]

    for p in payloads:
        req_url = f"{base_url}/agent/request/"
        data = json.dumps(p).encode('utf-8')
        req = urllib.request.Request(req_url, data=data, headers={
            "Content-Type": "application/json",
            "X-Agent-Key": api_key
        })

        try:
            with urllib.request.urlopen(req) as resp:
                res_data = json.loads(resp.read().decode('utf-8'))
                action_id = res_data["id"]
                status = res_data["status"]
                reason = res_data["reason"]
                print(f"[{p['action_type']}] Initial status: {status} | Reason: {reason}")

                if status == "pending":
                    poll_url = f"{base_url}/agent/request/{action_id}/"
                    for attempt in range(10):
                        time.sleep(2)
                        poll_req = urllib.request.Request(poll_url, headers={"X-Agent-Key": api_key})
                        try:
                            with urllib.request.urlopen(poll_req) as presp:
                                pdata = json.loads(presp.read().decode('utf-8'))
                                curr_status = pdata["status"]
                                print(f"  Poll {attempt+1}: status is {curr_status}")
                                if curr_status != "pending":
                                    break
                        except urllib.error.HTTPError as e:
                            print(f"  Poll error: {e.code}")
        except urllib.error.HTTPError as e:
            print(f"Request failed: {e.code} - {e.read().decode('utf-8')}")

if __name__ == '__main__':
    main()
