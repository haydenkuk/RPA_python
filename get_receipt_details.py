import requests
from bs4 import BeautifulSoup
import sys
import re
import traceback
# get cardconf(승인번호), cardno(카드번호), lineid(몰주문번호), vat(부가세), vatCode(과세형), subTotal(소계)
def get_receipt_details(url):
    req = requests.get(url=url)
    soup = BeautifulSoup(req.content, 'html.parser')
    div_content = soup.find('div', {'id': 'content'})
    all_ul = div_content.find_all('ul')
    ul_card = all_ul[0]
    li_details_receipt = ul_card.find_all('li')
    output = ''
    cardconf = re.findall(r'[0-9]+', li_details_receipt[0].text)[0].strip()
    print(f'cardconf:{cardconf}')
    cardno = li_details_receipt[1].text
    cardno = cardno.replace('카드번호(유효기간)', '')
    cardno = cardno.replace('(**/**)', '')
    print(f'cardno:{cardno}')
    lineid = li_details_receipt[5].text.split('PD')[1]

    
    ul_paid = all_ul[3]
    li_details_paid = ul_paid.find_all('li')
    
    vat = ''
    vat = li_details_paid[2].text.replace('부가세액', '')
    print(vat)
    vat = vat.replace(',', '')
    print(vat)
    vat = vat.strip()
    print(vat)
    vatcode = ''
    if int(vat) > 0:
        vatcode = '01'
    else:
        vatcode = '02'
    subtotal = div_content.find('div', {'class': 'total_box'}).text.replace('합계', '').replace(',', '').strip()
    
    output = f'{cardconf};{cardno};{lineid};{vat};{vatcode};{subtotal}'
    
    return output


if __name__ =="__main__":
    try:
        r = get_receipt_details(sys.argv[1])
        print(f'<{r}')
    except Exception as e:
        print(f'<{traceback.format_exc()}')