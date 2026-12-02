import pandas as pd
products = pd.DataFrame({
    'Product_ID': [1, 2, 3, 4, 5, 6, 6],
    'Product': [
        'Laptop', 'Mouse', 'Keyboard', 'Monitor',
        'Headphones', 'Webcam', 'Webcam'
    ],
    'Category': [
        'Electronics', 'Accessories', 'Accessories',
        'Electronics', 'Accessories', 'Accessories',
        'Accessories'
    ],
    'Price': [85000, 1500, 3500, 25000, 5000, 3000, 3000]
})
customers = pd.DataFrame({
    'Customer_ID': [101, 102, 103, 104, 105, 106],
    'Name': ['Alex', 'Max', 'John', 'Kate', 'Anna', 'Peter'],
    'City': ['Moscow', 'Kazan', 'Moscow', None, 'SPB', 'Kazan'],
    'Age': [22, 35, 17, 28, -5, 42]
})
orders = pd.DataFrame({
    'Order_ID': [1, 2, 3, 4, 5, 6, 7, 8, 8],
    'Customer_ID': [101, 102, 101, 103, 104, 105, 106, 101, 101],
    'Product_ID': [1, 2, 3, 2, 4, 5, 6, 3, 3],
    'Quantity': [1, 3, 2, 5, 1, 2, 4, 1, 1],
    'Date': [
        '2026-11-01', '2026-11-02', '2026-11-03',
        '2026-11-03', '2026-11-04', '2026-11-05',
        '2026-11-06', '2026-11-07', '2026-11-07'
    ],
    'Status': [
        'Completed', 'Completed', 'Completed',
        'Cancelled', 'Completed', 'Completed',
        'Completed', 'Completed', 'Completed'
    ]
})
# 1. Загрузка данных
products.to_csv('products.csv', index=False)
customers.to_csv('customers.csv', index=False)
orders.to_csv('orders.csv', index=False)

# 2. Исследование данных
# print(products.head(5) , products.shape,products.dtypes,products.isna().sum(),products.describe())
# print(customers.head(5),customers.shape,customers.dtypes,customers.isna().sum(),customers.describe())
# print(orders.head(5) , orders.shape,orders.dtypes,orders.isna().sum(),orders.describe())
# я это закомментировал чтобы в терминале не было слишком много информации

# 3. Очистка данных
# print(products.isna().sum())
products = products.drop_duplicates()
products = products[products['Price']>0]

# print(customers.isna().sum())
customers = customers.drop_duplicates()
customers.loc[customers['City'].isna(),'City']= 'Unknown'
customers = customers[(customers['Age']>0)&(customers['Age']<=120)]

# print(orders.isna().sum())
Orders = orders.drop_duplicates()
Orders = Orders[Orders['Status']=='Completed']
Orders['Date'] = pd.to_datetime(Orders['Date'])

# 4. Объединение таблиц
data = pd.merge(customers,Orders,on='Customer_ID')
data = pd.merge(data,products,on='Product_ID')
#используем merge так как есть общий столбец и на таблицах данные по разным параметрам

# 5. Создание новых столбцов
data['Total'] = data['Price']*data['Quantity']
data['Tax'] = (data['Total']*10)//100
data['Final_Price'] = data['Total']+data['Tax']

# 6. Общая статистика
print(f'Общая выручка магазина: {data['Final_Price'].sum()}')
print(f'Всего было продано: {data['Quantity'].sum()} товаров ')
print(f'Средняя стоимость заказа: {data['Final_Price'].mean()}')
print(f'Самый дорогой заказ: {data['Final_Price'].max()}')
print(f'Количество уникальный покупателей: {data.groupby('Name')['Name'].count().count()}')

# 7. Анализ категорий
Category = data.groupby('Category',as_index=False).agg(
    All_revenue = ('Final_Price','sum'),
    Quantity_all = ('Quantity','sum'),
    Average_Price = ('Price','mean'),
    Max_cost_order = ('Final_Price','max')
).sort_values('All_revenue',ascending=False)

# 8. Анализ покупателей
Customers = data.groupby("Name",as_index=False).agg(
    How_much_orders = ('Name','count'),
    to_give_away = ('Final_Price','sum'),
    Average_orders = ('Final_Price','mean')
)
print(f'Больше всего денег потратил: {Customers.sort_values('to_give_away',ascending=False).iloc[0,'Name']}')

# 9. Анализ городов
Cities = data.groupby('City',as_index=False)['Final_Price'].sum().sort_values('Final_Price',ascending=False)
print(f'Больше всего заказов было в городе: {data.groupby('City',as_index=False)['Quantity'].sum().sort_values('Quantity',ascending=False).loc[0,'City']}')

# 10. Сохранение отчёта
with pd.ExcelWriter('shop_report.xlsx',) as writer:
    data.to_excel(writer,sheet_name='Полная объединённая таблица с расчётами',index=False)
    Category.to_excel(writer,sheet_name='Статистика по категориям',index=False)
    Customers.to_excel(writer,sheet_name='Статистика по покупателям',index=False)
    Cities.to_excel(writer,sheet_name='Статистика по городам',index=False)

