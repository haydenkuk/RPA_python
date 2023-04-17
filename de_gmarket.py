from weblib.browser import Browser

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
    print(soup.prettify())


if __name__ == "__main__":
    run_de()