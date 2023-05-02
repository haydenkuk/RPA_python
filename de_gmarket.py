from weblib.browser import Browser
import sys
from selenium.webdriver.common.by import By
import traceback
import time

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
    browser.driver.get(url)
    tr_all = browser.driver.find_elements(By.XPATH, '//table[@class="b_table_grey"]/tbody/tr')
    len_tr_all = len(tr_all) - 1
    output = []
    for i in range(0, len_tr_all):
        tr = tr_all[i]
        item_name = ''
        td_all = tr.find_elements(By.XPATH, './td')
        if len(td_all) == 4:
            for i in range(3):
                try:
                    btn_receipt = td_all[0].find_element(By.XPATH, './div[@class="td_detail2"]/a')
                    line_id = str(td_all[0].find_element(By.XPATH, './div[@class="td_detail2"]').text).replace('카드전표', '').strip()
                    # url_receipt = f'https://receipt.gmarket.co.kr/Card/CardReceipt?contr_no={line_id}'
                    item_name = str(td_all[1].find_element(By.XPATH, './div[@class="td_info"]/ul/li[@class="tit_info"]').text).strip()
                    break
                except:
                    time.sleep(1)
                    pass
            try:
                option = str(td_all[1].find_element(By.XPATH, './div[@class="td_info"]/ul/li[@class="option"]').text).strip()
            except:
                option = ''
            btn_receipt.click()
            browser.driver.switch_to.window(browser.driver.window_handles[1])
            card_conf_num = ''
            card_num = ''
            vat = ''
            vatcode =''
            subtotal = ''
            for i in range(3):
                try:
                    bill_tables = browser.driver.find_elements(By.XPATH, '//table[@class="bill_typ1"]')
                    tr_all_receipt = bill_tables[0].find_elements(By.XPATH, './tbody/tr')
                    card_conf_num = str(tr_all_receipt[5].find_elements(By.XPATH, './td')[0].text).strip()
                    card_num = str(tr_all_receipt[3].find_elements(By.XPATH, './td')[0].text).strip()
                    vat = str(tr_all_receipt[11].find_element(By.XPATH, './td[@id="tdVat"]').text).strip().replace(',', '')
                    subtotal = str(tr_all_receipt[13].find_element(By.XPATH, './td').text).strip().replace(',', '')
                    vatcode = '02'
                    # print(f'vat:{vat}')
                    if '간이' not in vat and '개인' not in vat:
                        if int(vat) > 0:
                            vatcode = '01'
                    else:
                        vat = 0
                    browser.driver.close()
                    browser.driver.switch_to.window(browser.driver.window_handles[0])
                    sub_output = f'{item_name};;{option};;{card_conf_num};;{card_num};;{line_id};;{vat};;{vatcode};;{subtotal}'
                    break
                except:
                    time.sleep(1)
                    pass
            output.append(sub_output)
        
    len_output = len(output)
    stringify_output = ''
    for i in range(0, len_output):
        o = output[i]
        if i != (len_output - 1):
            o = o + '//'
        stringify_output += o
    
    return stringify_output


if __name__ == "__main__":
    # url = 'https://myg.gmarket.co.kr/Contract/ContractDetail?cartNo=5140586342'
    # id ='bringko'
    # pw = 'Z1uBJ2fkIsJ!'
    # print(run_de(url, id, pw))
    print(run_de(sys.argv[1], sys.argv[2], sys.argv[3]))