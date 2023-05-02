from fuzzywuzzy import fuzz
import sys
import re

def compare(input1:str, input2:str):
    lst_input1 = input1.split(';;')
    # print(lst_input1)
    input2 = sanitize_text(input2)
    highest_average_ratio = 0
    idx_option = 0
    for i in range(len(lst_input1)):
        input1 = sanitize_text(lst_input1[i])
        token_ratio = fuzz.token_set_ratio(input1, input2)
        normal_ratio = fuzz.ratio(input1, input2)
        ratio = (token_ratio + normal_ratio)/2
        # print(f'{token_ratio}/{normal_ratio}/{ratio}/{input1}/{input2}')
        if ratio > highest_average_ratio:
            highest_average_ratio = ratio
            idx_option = i
    
    return f'{idx_option};{highest_average_ratio}'


def sanitize_text(text):
    text = re.sub(r'\s\([0-9]+원\)', '', text)
    text = re.sub(r'\s\(\+[0-9]+원\)', '', text)  # 괄호 및 내용 제거
    text = text.lower()  # 알파벳 소문자로 변환
    text = text.strip()  # 텍스트 양옆 스페이스 제거

    return text

if __name__ == '__main__':
    print("<", compare(sys.argv[1], sys.argv[2]))