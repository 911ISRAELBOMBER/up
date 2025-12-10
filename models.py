from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class ProductType(Base):
    """Тип продукции: содержит коэффициент для расчёта материала."""
    __tablename__ = 'product_types'

    id = Column(Integer, primary_key=True)
    type_name = Column(String(100), unique=True, nullable=False)  # Например: "Паркетная доска"
    coefficient = Column(Float, nullable=False)  # Например: 4.34

    products = relationship("Product", back_populates="product_type")


class MaterialType(Base):
    """Тип материала: содержит процент брака."""
    __tablename__ = 'material_types'

    id = Column(Integer, primary_key=True)
    type_name = Column(String(100), unique=True, nullable=False)  # "Тип материала 1"
    defect_percent = Column(Float, nullable=False)  # в долях (0.001 = 0.1%)

    # Связь с продукцией не нужна напрямую — передаётся в метод расчёта по ID


class Partner(Base):
    """Партнёр компании."""
    __tablename__ = 'partners'

    id = Column(Integer, primary_key=True)
    partner_type = Column(String(10), nullable=False)  # ЗАО, ООО, ПАО, ОАО
    name = Column(String(255), nullable=False)
    director_fio = Column(String(255), nullable=False)
    email = Column(String(255))
    phone = Column(String(20))
    address = Column(String(500))
    inn = Column(String(12), unique=True, nullable=False)
    rating = Column(Integer, nullable=False)

    # Каскадное удаление истории продаж
    sales_history = relationship(
        "Sale",
        back_populates="partner",
        cascade="all, delete-orphan"
    )


class Product(Base):
    """Продукция компании."""
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True)
    product_type_id = Column(Integer, ForeignKey('product_types.id'), nullable=False)
    name = Column(String(255), nullable=False)
    sku = Column(String(50), unique=True, nullable=False)  # Артикул
    min_price = Column(Float, nullable=False)  # Минимальная стоимость для партнёра

    product_type = relationship("ProductType", back_populates="products")
    sales_history = relationship("Sale", back_populates="product")


class Sale(Base):
    """История продаж: связь партнёр — продукция."""
    __tablename__ = 'sales_history'

    id = Column(Integer, primary_key=True)
    partner_id = Column(Integer, ForeignKey('partners.id', ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    sale_date = Column(Date, nullable=False)

    partner = relationship("Partner", back_populates="sales_history")
    product = relationship("Product", back_populates="sales_history")

    # Ограничение: количество > 0
    __table_args__ = (
        CheckConstraint('quantity > 0', name='check_quantity_positive'),
    )