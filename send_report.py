import sys
import requests

def send_google_sheet(data:dict):
        headers = {'Content-Type': 'application/json; charset=UTF-8'}
        url = 'https://script.google.com/macros/s/AKfycbx6tjBkkZr1bZXcKMP95FRRcHg7sFDKw8punf3TbcMFEddPuwi6zNGAhgUOHAhdADp0iA/exec'
        requests.post(url, headers=headers, json=data)
        print('send_google_sheet, data sent:', data)

def get_data(num_orders_processed, site_name:str):
    data = {
        'num_orders': num_orders_processed,
        'site': site_name.lower(),
        'scope': '해외',
        'header': 'append'
    }

    return data

if __name__=="__main__":
    data = get_data(sys.argv[1], sys.argv[2])
    send_google_sheet(data)

