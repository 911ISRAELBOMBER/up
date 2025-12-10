# utils/calculations.py
from db import SessionLocal
from models import ProductType, MaterialType
import math

def calculate_material(
    product_type_id: int,
    material_type_id: int,
    quantity: int,
    param1: float,
    param2: float
) -> int:
    """
    Рассчитывает необходимое количество материала для производства продукции.

    Параметры:
        product_type_id (int): ID типа продукции
        material_type_id (int): ID типа материала
        quantity (int): Количество единиц продукции (≥1)
        param1, param2 (float): Параметры продукции (например, длина и ширина), >0

    Возвращает:
        int: Количество материала (целое, округлённое вверх) или -1 при ошибке.
    """
    # Валидация входных данных
    if quantity <= 0:
        return -1
    if param1 <= 0 or param2 <= 0:
        return -1

    session = SessionLocal()
    try:
        # Получаем коэффициент типа продукции
        product_type = session.query(ProductType).filter(
            ProductType.id == product_type_id
        ).first()
        if not product_type:
            return -1

        # Получаем процент брака материала
        material_type = session.query(MaterialType).filter(
            MaterialType.id == material_type_id
        ).first()
        if not material_type:
            return -1

        # Расчёт
        material_per_unit = param1 * param2 * product_type.coefficient
        total_material_before_waste = material_per_unit * quantity

        # Учёт брака: делим на (1 - defect)
        defect = material_type.defect_percent  # уже доля (например, 0.001)
        if defect >= 1.0:
            return -1  # некорректный % брака (≥100%)

        total_material_with_waste = total_material_before_waste / (1.0 - defect)

        # Округляем вверх  нельзя использовать "неполный" материал
        result = math.ceil(total_material_with_waste)

        return result

    except Exception:
        return -1
    finally:
        session.close()