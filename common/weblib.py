import requests, json, time, os


def godomall_url(url):

	session = requests.Session()
	file_exists = os.path.exists('godomall_credentials.json')
	if file_exists:
		with open('godomall_credentials.json', 'r') as json_input:
			cookies = json.load(json_input)
			session.cookies.update(cookies)
	retry_count = 0

	while True:
		if retry_count > 3:
			return '<01>'
		try:
			response = session.get(url)
			if 'location.replace(\'../login/login.php\')' in response.text:
				form_data = {'returnUrl': '', 'close': '', 'm_id': 'kevin@bringko.com', 'password': 'Vita.brevi5b', 'save_login_status': 'y'}
				response = session.post('https://bringko.com/shop/member/login_ok.php', data=form_data)

				with open('godomall_credentials.json', 'w') as json_output:
					json.dump(session.cookies.get_dict(), json_output)
			else:
				return response
		except:
			time.sleep(10)
		retry_count += 1