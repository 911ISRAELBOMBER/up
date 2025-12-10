import Pandas as pd
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from db import SessionLocal
from models import Partner, Product, ProductType, MaterialType, Sale

session = SessionLocal()

try:
    # 1. Типы продукции
    df_pt = pd.read_excel("Product_type_import.xlsx")
    for _, row in df_pt.iterrows():
        pt = ProductType(
            type_name=row["Тип продукции"],
            coefficient=float(row["Коэффициент типа продукции"])
        )
        session.add(pt)
    session.commit()
    print("ProductType импортированы")

    # 2. Типы материалов
    df_mt = pd.read_excel("Material_type_import.xlsx")
    for _, row in df_mt.iterrows():
        pct_str = str(row["Процент брака материала "]).strip().replace('%', '')
        defect = float(pct_str) / 100.0
        mt = MaterialType(
            type_name=row["Тип материала"],
            defect_percent=defect
        )
        session.add(mt)
    session.commit()
    print("MaterialType импортированы")

    # 3. Партнёры
    df_p = pd.read_excel("Partners_import.xlsx")
    for _, row in df_p.iterrows():
        partner = Partner(
            partner_type=row["Тип партнера"],
            name=row["Наименование партнера"],
            director_fio=row["Директор"],
            email=row["Электронная почта партнера"],
            phone=row["Телефон партнера"],
            address=row["Юридический адрес партнера"],
            inn=str(row["ИНН"]),
            rating=int(row["Рейтинг"])
        )
        session.add(partner)
    session.commit()
    print("Partners импортированы")

    # 4. Продукция
    df_pr = pd.read_excel("Products_import.xlsx")
    for _, row in df_pr.iterrows():
        pt = session.query(ProductType).filter(ProductType.type_name == row["Тип продукции"]).first()
        if not pt:
            print(f"⚠️ Тип продукции '{row['Тип продукции']}' не найден!")
            continue
        product = Product(
            product_type_id=pt.id,
            name=row["Наименование продукции"],
            sku=str(row["Артикул"]),
            min_price=float(row["Минимальная стоимость для партнера"])
        )
        session.add(product)
    session.commit()
    print("Products импортированы")

    # 5. История продаж
    df_sales = pd.read_excel("Partner_products_import.xlsx")
    for _, row in df_sales.iterrows():
        partner = session.query(Partner).filter(Partner.name == row["Наименование партнера"]).first()
        if not partner:
            print(f"⚠️ Партнёр '{row['Наименование партнера']}' не найден!")
            continue
        product = session.query(Product).filter(Product.name == row["Продукция"]).first()
        if not product:
            print(f"⚠️ Продукт '{row['Продукция']}' не найден!")
            continue
        sale = Sale(
            partner_id=partner.id,
            product_id=product.id,
            quantity=int(row["Количество продукции"]),
            sale_date=up.to_datetime(row["Дата продажи"]).date()
        )
        session.add(sale)
    session.commit()
    print("Sales_history импортирована")

except Exception as e:
    session.rollback()
    print("Ошибка при импорте:", e)
finally:
    session.close()