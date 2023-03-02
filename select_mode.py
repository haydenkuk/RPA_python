import traceback
import tkinter as tk

def select_mode():
    width = 500
    height = 250
    main = tk.Tk()
    main.geometry(f'{width}x{height}')
    main.title('주문 유형선택')
    label = tk.Label(main, text='주문유형을 선택해주세요. 입력이 없을 경우 자동으로 "NORMAL"로 실행됩니다.', width=20, height=2)
    label.pack(fill=tk.X, expand=True,side=tk.TOP)
    
    options = ['NORMAL', 'PROMOTION']
    str_var = tk.StringVar()
    str_var.set(options[0])
    option_menu = tk.OptionMenu(main, str_var, *options).pack(side=tk.TOP, anchor='n')
    button = tk.Button(main, text='설정확인', command=lambda: action_button_press(main=main))
    button.pack(side=tk.TOP,)
    second = 1000
    minute = second * 60
    main.after(minute*30, lambda:main.destroy())
    main.protocol('WM')
    main.mainloop()

    return f'< {str_var.get()}'
    
def action_button_press(main:tk.Tk):
    main.destroy()
    main.quit()

if __name__ == "__main__":
    try:
        result = select_mode()
        print(result)
    except:
        print(f'<ERROR:{traceback.format_exc()}')