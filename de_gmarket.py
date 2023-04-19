from weblib.browser import Browser
import sys

def run_de(url, id, pw):
    login_url = 'https://signinssl.gmarket.co.kr/login/login?url=https://www.gmarket.co.kr/'
    browser = Browser(
        id,
                            login_url,
                            [
                                {'type': 'input', 'selector': 'getElementById("typeMemberInputId")', 'value': id},
                                {'type': 'input', 'selector': 'getElementById("typeMemberInputPassword")', 'value': pw},
                                {'type': 'submit', 'selector': 'id', 'selVal': 'btn_memberLogin', 'method': 'click'}
                            ]
    )
    
    soup = browser.get(url)
    table = soup.find('table', {'class': 'b_table_grey'})
    tbody = table.find('tbody', recursive=False)
    tr_all = tbody.find_all('tr', recursive=False)
    len_tr_all = len(tr_all)-1
    output = ''
    for i in range(0, len_tr_all):
        sub_output = ''
        tr = tr_all[i]
        td_id = tr.find_all('td', recursive=False)[0]
        id = str(td_id.find('div', recursive=False).text).strip()
        url_receipt = f'https://receipt.gmarket.co.kr/Card/CardReceipt?contr_no={id}'
        td = tr.find_all('td', recursive=False)[1]
        print(f'td:{td}')
        li_all = td.find('div').find('ul').find_all('li')
        print(f'li_all:{li_all}')
        item_name = str(li_all[1].text).strip()
        option = str(li_all[3].text).strip()
        sub_output = f'{item_name};{option}'
        output += sub_output

    print(output)
    


if __name__ == "__main__":
    url = 'https://myg.gmarket.co.kr/Contract/ContractDetail?cartNo=5135122980'
    id ='bringko1'
    pw = 'fE!P!5DrQT#'
    run_de(url, id, pw)
    # run_de(sys.argv[1], sys.argv[2], sys.argv[3])