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
    tbody = table.find('tbody')
    tr_all = tbody.find_all('tr')
    len_tr_all = len(tr_all)-1
    output = ''
    for i in range(0, len_tr_all):
        sub_output = ''
        tr = tr_all[i]
        div_info = tr.find('div', {'class': 'td_info'})
        item_name = str(div_info.find('li', {'class': 'tit_info'}).text).strip()
        option = str(div_info.find('li', {'class': 'option'})).strip()
        sub_output = f'{item_name};{option}'
        output += sub_output

    print(output)
    


if __name__ == "__main__":
    run_de(sys.argv[1], sys.argv[2], sys.argv[3])