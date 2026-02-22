from peewee import * # ORM либа
import os
import json
import pymysql
"""Работа с датами и полями ввода дат"""
import datetime
from datetime import date
from tkcalendar import DateEntry
"""Работа с рассылкой"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
pymysql.install_as_MySQLdb() 
"""Работа GUI"""
import tkinter as tk
from tkinter import ttk, messagebox

def isEmptyJSON(parameters) -> bool:
    if not parameters:
        return True
    else:
        return False
def isFileExists(path: str) -> bool:
    if os.path.exists(path) and (os.path.getsize(path) > 0):
        return True
    else:
        return False 

class EmailSender:
    def __init__(self):
        self.email_settings_file = ".env/emal_settings.json"
        self.parameters = self.load_email_parameters(self.email_settings_file)
        self.server = self.connect(self.parameters)
    def load_email_parameters(self, settings_path: str) -> dict:
        if not isFileExists(settings_path):
            messagebox.showerror(f"Файл {settings_path} не найден")
            return # type: ignore
        try:
            # загрузка данных
            with open(settings_path, "r", encoding="utf-8") as f:
                parameters = json.load(f)
            if not parameters: # сработает на {} или []
                messagebox.showerror(f"Файл {settings_path} не содержит настроек (пуст)")
                return # type: ignore
            """Возвращение данных"""
            return parameters
        except json.JSONDecodeError as e:
            messagebox.showerror("Ошибка", "Ошибка синтаксиса в JSON: {e}")
            return # type: ignore
    def connect(self, parameters: dict) -> smtplib.SMTP:
        try:
            server = smtplib.SMTP(parameters["smtp_server"], parameters["smtp_port"])
            server.starttls()
            server.login(parameters["sender_email"], parameters["sender_password"])
            return server
        except Exception as e:
            messagebox.showerror(f"Ошибка подключения: {e}")
            return # type: ignore
    def send_message(self, recipient_email, subject, body):
        if not self.server:
            messagebox.showerror("Ошибка", "Подключение отсуствует!")
            return False
        try:
            message = MIMEMultipart()
            message['From'] = self.parameters['sender_email']
            message['To'] = recipient_email
            message['Subject'] = subject
            message.attach(MIMEText(body, 'plain'))
            self.server.send_message(message)
            return True
        except Exception as e:
            messagebox.showerror(f"Ошибка", "Ошибка отправки! {e}")
            return False
    def diconnect(self):
        if self.server:
            self.server.quit()
            self.server = None
class Backend_jkh:
    def __init__(self):
        self.db_settings_file = ".env/database_settings.json"
        self.db_parameters = self.load_db_parameters(self.db_settings_file)
        self.db_connect = self.create_and_connect(self.db_parameters)
    
    def load_db_parameters(self, settings_path: str) -> dict:
        if not isFileExists(settings_path):
            raise FileNotFoundError(f"Файл {settings_path} не найден")
        try:
            # загрузка данных
            with open(settings_path, "r", encoding="utf-8") as f:
                parameters = json.load(f)
            if not parameters: # сработает на {} или []
                raise ValueError(f"Файл {settings_path} не содержит настроек (пуст)")
            """Возвращение данных"""
            return parameters
        except json.JSONDecodeError as e:
            raise ValueError(f"Ошибка синтаксиса в JSON: {e}")

    def create_and_connect(self, parameters: dict) -> MySQLDatabase:
        try:
            db = MySQLDatabase(
                database=parameters.get("database"),
                user=parameters.get("user"),
                password=parameters.get("password"),
                host=parameters.get("host", "localhost"), # дефолтное значение
                port=int(parameters.get("port", 3306))    # приведение к числу
            )
            db.connect()
            return db
        except KeyError as e:
            raise ValueError(f"В словаре параметров отсутствует обязательный ключ: {e}")
        except OperationalError as e:
            raise ConnectionError(f"Ошибка подключения к MariaDB: {e}") from e
        except Exception as e:
            raise RuntimeError(f"Непредвиденная ошибка при инициализации БД: {e}") from e
    def diconect(self):
        self.db_connect.close()

"""Создание подключения и настройка"""
backend_jkh = Backend_jkh()
"""Базовый класс, который содержит подключение"""
class BaseModel(Model):
    class Meta:
        database = backend_jkh.db_connect


"""Классы сущностей из БД"""
class PropertyType(BaseModel):
    id_type = AutoField(primary_key=True)
    name = CharField(max_length=100)
class Source(BaseModel):
    id_source = AutoField(primary_key=True)
    name = CharField(max_length=100)
class Status(BaseModel):
    idStatus = AutoField(primary_key=True)
    name = CharField(max_length=100)
class Lodger(BaseModel):
    id_lodger = AutoField(primary_key=True)
    last_name = CharField(max_length=100)
    first_name = CharField(max_length=100)
    surname = CharField(max_length=100)
    telephone = CharField(max_length=100)
    email = CharField(max_length=100)
class Account(BaseModel):
    id_account = AutoField(primary_key=True)
    lodger = ForeignKeyField(Lodger, backref='lodger', on_delete='CASCADE', on_update='CASCADE', column_name='id_lodger')
    address = CharField(max_length=100)
    square = DecimalField(max_digits=10, decimal_places=2)
    benefit = BooleanField(default=False)
    propert_type = ForeignKeyField(PropertyType, backref='propertyType', on_delete='CASCADE', on_update='CASCADE', column_name='propert_type')
class Payment(BaseModel):
    id_payment = AutoField(primary_key=True)
    account = ForeignKeyField(Account, backref='payments', on_delete='CASCADE', on_update='CASCADE', column_name='id_account')
    summ = DecimalField(max_digits=10, decimal_places=2)
    transaction_id =  CharField(max_length=100)
    source = ForeignKeyField(Source, backref='source', on_delete='CASCADE', on_update='CASCADE', column_name='id_source')
class Accrual(BaseModel):
    id_accrual = AutoField(primary_key=True)
    account = ForeignKeyField(Account, backref='accruals', on_delete='CASCADE', on_update='CASCADE', column_name='id_account')
    period = DateField()
    summ = DecimalField(max_digits=10, decimal_places=2)
    services_composition = CharField(max_length=500)
    formation_date = DateField()
class Debtor(BaseModel):
    id_debtor = AutoField(primary_key=True)
    account = ForeignKeyField(Account, backref='debtors', on_delete='CASCADE', on_update='CASCADE', column_name='id_account')
    summ = DecimalField(max_digits=10, decimal_places=2)
    period = DateField()
    status = ForeignKeyField(Status, backref='status', on_delete='CASCADE', on_update='CASCADE', column_name='status')
    production_date = DateField()

"""Класс GUI приложения"""
class MyAppGUI:
    def __init__(self, root, email_connect: None):
        """Настройка окна"""
        self.email_connect = email_connect
        self.root = root
        self.root.title("Администратор")
        self.root.state('zoomed') 
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        """Создание вкладок"""
        notebook = ttk.Notebook(self.root)
        notebook.grid(sticky='nsew')
        self.tab1 = ttk.Frame(notebook)
        self.tab2 = ttk.Frame(notebook)
        self.tab3 = ttk.Frame(notebook)
        notebook.add(self.tab1, text='Дичные счета')
        notebook.add(self.tab2, text='Начисления')
        notebook.add(self.tab3, text='Должники')
        """Инициализация содержимого вкладок"""
        self.make_tab1()
        self.make_tab2()
        self.make_tab3()
        
    def make_tab1(self):
        """Вкладка 1"""
        # Зона под поля и кнопки
        self.head_frame1 = ttk.Frame(self.tab1)
        self.head_frame1.grid(row=0, column=0, sticky='ew', pady=5)
        # зона под таблицу
        self.table_frame1 = ttk.Frame(self.tab1)
        self.table_frame1.grid(row=1, column=0, sticky='nsew')
        # Разрешаем таблице растягиваться
        self.tab1.grid_rowconfigure(1, weight=1)
        self.tab1.grid_columnconfigure(0, weight=1)
        # Ниже представлено содержимое вкладки 1
        """Здесь кнопки и поля ввода"""
        # кнопки
        ttk.Button(self.head_frame1, text="Добавить", command=self.add_account).grid(row=0, column=0, padx=5)
        ttk.Button(self.head_frame1, text="Изменить", command=self.update_account).grid(row=0, column=1, padx=5)
        ttk.Button(self.head_frame1, text="Удалить", command=self.del_account).grid(row=0, column=2, padx=5)
        # выпадающие списки
        self.id_var1 = 0

        ttk.Label(self.head_frame1, text="жилец").grid(row=0, column=3, padx=5)
        self.combobox1 = ttk.Combobox(
            self.head_frame1,
            values=[],
            width=35
        )
        self.combobox1.grid(row=0, column=4, padx=5)
        self.update_combobox1()

        ttk.Label(self.head_frame1, text="тип собственности").grid(row=0, column=5, padx=5)
        self.combobox2 = ttk.Combobox(
            self.head_frame1,
            values=[],
            width=15
        )
        self.combobox2.grid(row=0, column=6, padx=5)
        self.update_combobox2()
        
        
        # поля ввода
        ttk.Label(self.head_frame1, text="адрес").grid(row=1, column=0, padx=5)
        self.text_field1 = ttk.Entry(self.head_frame1, width=50)
        self.text_field1.grid(row=1, column=1, padx=5, pady=5)

        ttk.Label(self.head_frame1, text="площадь м²").grid(row=1, column=2, padx=5)
        self.text_field2 = ttk.Entry(self.head_frame1, width=8)
        self.text_field2.grid(row=1, column=3, padx=5, pady=5)
        # чекбокс
        self.benefit_var = tk.BooleanVar(value=False)
        self.checkbox1 = ttk.Checkbutton(
            self.head_frame1,
            text="Льгота",
            variable=self.benefit_var
        )
        self.checkbox1.grid(row=1, column=4, padx=5)
        """Здесь таблица"""
        columns_table_1 = {
            'id_account': 'id',
            'lodger': 'жилец',
            'address': 'адрес',
            'square': 'площадь м²',
            'benefit': 'Льгота',
            'propert_type': 'Тип собственности',
        }
        self.table1 = ttk.Treeview(self.table_frame1, columns=tuple(columns_table_1.keys()), show='headings')
        for key, value in columns_table_1.items():
            self.table1.heading(key, text=value)
        self.table1.grid(row=0, column=0, sticky='nsew')
        self.update_account_table()
        scrollbar1 = ttk.Scrollbar(self.table_frame1, orient='vertical', command=self.table1.yview)
        scrollbar1.grid(row=0, column=1, sticky='ns')
        self.table1.configure(yscrollcommand=scrollbar1.set)
        self.table1.bind('<<TreeviewSelect>>', self.on_table1_select)
    def make_tab2(self):
        """Вкладка 2"""
        # Зона под поля и кнопки
        self.head_frame2 = ttk.Frame(self.tab2)
        self.head_frame2.grid(row=0, column=0, sticky='ew', pady=5)
        # зона под таблицу
        self.table_frame2 = ttk.Frame(self.tab2)
        self.table_frame2.grid(row=1, column=0, sticky='nsew')
        # Разрешаем таблице растягиваться
        self.tab2.grid_rowconfigure(1, weight=1)
        self.tab2.grid_columnconfigure(0, weight=1)
        # Ниже представлено содержимое вкладки 2
        """Здесь кнопки и поля ввода"""
        ttk.Button(self.head_frame2, text="Добавить начисление", command=self.add_accrual).grid(row=0, column=0, padx=5)
        self.id_var1 = 0

        ttk.Label(self.head_frame2, text="Счет").grid(row=0, column=1, padx=5)
        self.combobox3 = ttk.Combobox(
            self.head_frame2,
            values=[],
            width=60
        )
        self.combobox3.grid(row=0, column=2, padx=5)
        self.update_combobox3()
        # поля ввода
        ttk.Label(self.head_frame2, text="период").grid(row=1, column=0, padx=5)
        self.date_field1 = DateEntry(
            self.head_frame2,
            date_pattern='dd.mm.yyyy'
        )
        self.date_field1.grid(row=1, column=1, padx=5)
        
        ttk.Label(self.head_frame2, text="Сумма начисления").grid(row=1, column=2, padx=5)
        self.text_field3 = ttk.Entry(self.head_frame2, width=10)
        self.text_field3.grid(row=1, column=3, padx=5, pady=5)

        ttk.Label(self.head_frame2, text="Состав услуг").grid(row=1, column=4, padx=5)
        self.text_field4 = ttk.Entry(self.head_frame2, width=70)
        self.text_field4.grid(row=1, column=5, padx=5, pady=5)
        """Таблица"""
        columns_table_2 = {
            'id_accrual': 'id',
            'account':'счет',
            'period': 'период',
            'summ': 'сумма',
            'services_composition': 'состав платежа',
            'formation_date': 'дата формирования',
        }
        self.table2 = ttk.Treeview(self.table_frame2, columns=tuple(columns_table_2.keys()), show='headings')
        for key, value in columns_table_2.items():
            self.table2.heading(key, text=value)
        self.table2.grid(row=0, column=0, sticky='nsew')
        self.update_accrual_table()
        scrollbar2 = ttk.Scrollbar(self.table_frame2, orient='vertical', command=self.table2.yview)
        scrollbar2.grid(row=0, column=1, sticky='ns')
        self.table2.configure(yscrollcommand=scrollbar2.set)
        self.table2.bind('<<TreeviewSelect>>', self.on_table2_select)
    def make_tab3(self):
        """Вкладка 3"""
        # Зона под поля и кнопки
        self.head_frame3 = ttk.Frame(self.tab3)
        self.head_frame3.grid(row=0, column=0, sticky='ew', pady=5)
        # зона под таблицу
        self.table_frame3 = ttk.Frame(self.tab3)
        self.table_frame3.grid(row=1, column=0, sticky='nsew')
        # Разрешаем таблице растягиваться
        self.tab3.grid_rowconfigure(1, weight=1)
        self.tab3.grid_columnconfigure(0, weight=1)
        ttk.Button(self.head_frame3, text="Отправить уведомления", command=self.send_message).grid(row=0, column=0, padx=5)
        # Ниже представлено содержимое вкладки 1
        columns_table_3 = {
            'id_debtor': 'id',
            'lodger_fio':'должник',
            'lodger_email':'почта',
            'summ':'сумма',
            'period': 'период',
            'status': 'статус',
            'production_date': 'дата постановки',
        }
        self.table3 = ttk.Treeview(self.table_frame3, columns=tuple(columns_table_3.keys()), show='headings')
        for key, value in columns_table_3.items():
            self.table3.heading(key, text=value)
        self.table3.grid(row=0, column=0, sticky='nsew')
        self.update_debtor_table()
        scrollbar3 = ttk.Scrollbar(self.table_frame3, orient='vertical', command=self.table3.yview)
        scrollbar3.grid(row=0, column=1, sticky='ns')
        self.table3.configure(yscrollcommand=scrollbar3.set)
        
    def update_account_table(self):
        """Функция образается к базе и обновляет таблицу на первой вкладке"""
        # очистка прошлых записей
        for item in self.table1.get_children():
            self.table1.delete(item)
        request = Account.select()
        for account in request:
            row = []
            row.append(account.id_account)
            row.append(account.lodger.last_name + " " + account.lodger.first_name + " " + account.lodger.surname)
            row.append(account.address)
            row.append(account.square)
            if account.benefit:
                row.append("да")
            else:
                row.append("нет")
            row.append(account.propert_type.name)
            self.table1.insert('', 'end', values=row) 
    def update_combobox1(self):
        """функция отправляет запрос к БД, получая список жильцов
        и вносит их ФИО в combobox1"""
        request = Lodger.select()
        new_values = ['не выбран']
        for lodger in request:
            row = f"{lodger.last_name} {lodger.first_name} {lodger.surname}"
            new_values.append(row)
        self.combobox1['values'] = new_values
        self.combobox1.current(0)
    def update_combobox2(self):
        """функция отправляет запрос к БД, получая список типов собсвтенности
        и вносит их название в combobox2"""
        request = PropertyType.select()
        new_values = ['не выбран']
        for ptype in request:
            row = ptype.name
            new_values.append(row)
        self.combobox2['values'] = new_values
        self.combobox2.current(0)    
    def on_table1_select(self, event):
        """Срабатывает при выборе строки в таблице"""
        selected = self.table1.selection()
        if selected:
            item = self.table1.item(selected[0])
            values = item['values']
            # Загружаем данные в поля ввода
            self.id_var1 = int(values[0])  # type: ignore
            self.combobox1.set(values[1])

            self.text_field1.delete(0, tk.END)
            self.text_field1.insert(0, values[2])
            self.text_field2.delete(0, tk.END)
            self.text_field2.insert(0, values[3])
            if values[4] == "да":
                self.benefit_var.set(True)
            else:
                self.benefit_var.set(False)
            self.combobox2.set(values[5])
    def add_account(self):
        if self.combobox1.get() == "не выбран":
            messagebox.showerror("Ошибка", "Не выбран жилец!")
            return
        if self.combobox2.get() == "не выбран":
            messagebox.showerror("Ошибка", "Тип собствнности не выбран!")
            return
        if self.text_field1.get() == "":
            messagebox.showerror("Ошибка", "Введите адрес!")
            return
        if self.text_field2.get() == "":
            messagebox.showerror("Ошибка", "Введите площадь!")
            return
        for char in self.text_field2.get():
            if char not in "0123456789.":
                messagebox.showerror("Ошибка", "Площадь должна быть числом!")
                return
        try:
            acc = Account()
            # наёдем жильца
            acc.lodger = Lodger.get(Lodger.last_name == self.combobox1.get().strip(" ")[0] &
                            Lodger.first_name == self.combobox1.get().strip(" ")[1] &
                            Lodger.surname == self.combobox1.get().strip(" ")[2])
            acc.address = self.text_field1.get() # type: ignore
            acc.square = self.text_field2.get() # type: ignore
            acc.benefit = self.benefit_var  # type: ignore
            acc.propert_type = PropertyType.get(PropertyType.name == self.combobox2.get())
            acc.save()
            messagebox.showinfo("Успех", "Запись добавлена")
            self.update_account_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    def update_account(self):
        if self.id_var1 == 0:
            messagebox.showerror("Ошибка", "Не выбран счет для изменения!")
            return
        if self.combobox1.get() == "не выбран":
            messagebox.showerror("Ошибка", "Не выбран жилец!")
            return
        if self.combobox2.get() == "не выбран":
            messagebox.showerror("Ошибка", "Тип собствнности не выбран!")
            return
        if self.text_field1.get() == "":
            messagebox.showerror("Ошибка", "Введите адрес!")
            return
        if self.text_field2.get() == "":
            messagebox.showerror("Ошибка", "Введите площадь!")
            return
        for char in self.text_field2.get():
            if char not in "0123456789.":
                messagebox.showerror("Ошибка", "Площадь должна быть числом!")
                return
        try:
            acc = Account()
            # наёдем жильца
            acc.id_account = self.id_var1  # type: ignore
            acc.lodger = Lodger.get(Lodger.last_name == self.combobox1.get().strip(" ")[0] &
                            Lodger.first_name == self.combobox1.get().strip(" ")[1] &
                            Lodger.surname == self.combobox1.get().strip(" ")[2])
            acc.address = self.text_field1.get() # type: ignore
            acc.square = self.text_field2.get() # type: ignore
            acc.benefit = self.benefit_var  # type: ignore
            acc.propert_type = PropertyType.get(PropertyType.name == self.combobox2.get())
            acc.save()
            messagebox.showinfo("Успех", "Запись успешно изменена")
            self.update_account_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))
    def del_account(self):
        if self.id_var1 != 0:
            try:
                deleted = Account.delete_by_id(int(self.id_var1))
                if deleted:
                    messagebox.showinfo("Успех", "Лицевой счет удален")
                    self.update_account_table()
                    self.id_var1 = 0
                else:
                    messagebox.showwarning("Внимение", "Счет не найден")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        else:
            messagebox.showwarning("Внимение", "Счет для удаления не выбран")
    def update_combobox3(self):
        request = Account.select()
        new_values = ['0: не выбран']
        for account in request:
            row = f"{account.id_account}: {account.address} | {account.propert_type.name}"
            new_values.append(row)
        self.combobox3['values'] = new_values
        self.combobox3.current(0)
    def update_accrual_table(self):
        """Функция образается к базе и обновляет таблицу на первой вкладке"""
        # очистка прошлых записей
        for item in self.table2.get_children():
            self.table2.delete(item)
        request = Accrual.select()
        for accrual in request:
            row = []
            row.append(accrual.id_accrual)
            row.append(f"{accrual.account.id_account}: {accrual.account.address} | {accrual.account.propert_type.name}")
            row.append(accrual.period)
            row.append(accrual.summ)
            row.append(accrual.services_composition)
            row.append(accrual.formation_date)
            self.table2.insert('', 'end', values=row)         
    def on_table2_select(self, event):
        """Срабатывает при выборе строки в таблице"""
        selected = self.table2.selection()
        if selected:
            item = self.table2.item(selected[0])
            values = item['values']
            # Загружаем данные в поля ввода
            self.id_var2 = int(values[0])  # type: ignore
            self.combobox3.set(values[1])
            self.date_field1.set_date(date(
                int(values[2].split("-")[0]),
                int(values[2].split("-")[1]),
                int(values[2].split("-")[2]),
            ))
            self.text_field3.delete(0, tk.END)
            self.text_field3.insert(0, values[3])
            self.text_field4.delete(0, tk.END)
            self.text_field4.insert(0, values[4])          
    def add_accrual(self):
        if self.combobox3.get() == "0: не выбран":
            messagebox.showerror("Ошибка", "Не выбран счет!")
            return
        if self.text_field3.get() == "":
            messagebox.showerror("Ошибка", "Введите сумму!")
            return
        if self.text_field4.get() == "":
            messagebox.showerror("Ошибка", "Введите состав усдуг!")
            return
        for char in self.text_field3.get():
            if char not in "0123456789.":
                messagebox.showerror("Ошибка", "Сумма должна быть числом!")
                return
        try:
            acc = Accrual()
            acc.account = Account.get(Account.id_account == self.combobox3.get().split(":")[0])
            acc.services_composition = self.text_field4.get() # type: ignore
            acc.summ = self.text_field3.get() # type: ignore
            acc.period = self.date_field1.get_date()
            acc.formation_date = datetime.date.today() # type: ignore
            acc.save()
            messagebox.showinfo("Успех", "Запись добавлена")
            self.update_accrual_table()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))            
    def update_debtor_table(self):
        # очистка прошлых записей
        for item in self.table3.get_children():
            self.table3.delete(item)
        request = Debtor.select()
        for debtor in request:
            row = []
            row.append(debtor.id_debtor)
            row.append(f"{debtor.account.lodger.last_name} {debtor.account.lodger.first_name} {debtor.account.lodger.surname}")
            row.append(debtor.account.lodger.email)
            row.append(debtor.summ)
            row.append(debtor.period)
            row.append(debtor.status.name)
            row.append(debtor.production_date)
            self.table3.insert('', 'end', values=row)  
    def send_message(self):
        if self.email_connect is None:
            messagebox.showerror("Ошибка", "Отсутсвует подключение к email серверу!")
            return
        request = Debtor.select()
        count_of_debtors = len(request)
        if count_of_debtors == 0:
            messagebox.showinfo("Предупреждение", "Не найдено ни одного должника!")
        count_of_informed = 0
        for debtor in request:
            if debtor.status.name == "В работе" and debtor.account.lodger.email is not None:
                try:
                    count_of_informed += 1
                    recipient_email = debtor.account.lodger.email
                    subject = "Уведомление о задолженности!"
                    body = f"Здравсвствуйте, {debtor.account.lodger.last_name} {debtor.account.lodger.first_name} {debtor.account.lodger.surname}!\n"\
                    f"Сообщаем вам о наличии задолженности в размере {debtor.summ} по счету:\n"\
                    f"{debtor.account.id_account} {debtor.account.address}"
                    self.email_connect.send_message(recipient_email=recipient_email, subject=subject, body=body)
                except:
                    pass
        if count_of_debtors != 0 and count_of_informed == 0:
            messagebox.showerror("Ошибка", "Не удалось отправить запросы")
        else:
            messagebox.showinfo("Отправлено", f"Доставлено {count_of_informed}/{count_of_debtors} уведомлений")
emailSender = EmailSender() # создание подключения к email серверу
root = tk.Tk() # создание окна
app = MyAppGUI(root, emailSender) # инициализация класса приложения
root.mainloop() # запуск главног цикла
emailSender.diconnect() # отключение от email сервера после выхода
backend_jkh.diconect() # отключение от БД сервера