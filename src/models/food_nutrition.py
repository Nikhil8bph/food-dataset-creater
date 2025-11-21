from typing import List, Optional
from pydantic import BaseModel, Field


class FoodNutrition(BaseModel):
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    description: Optional[str] = None
    serving_size: float = 100.0
    serving_unit: str = "g"
    
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    
    fiber_g: Optional[float] = None
    sugar_g: Optional[float] = None
    saturated_fat_g: Optional[float] = None
    trans_fat_g: Optional[float] = None
    cholesterol_mg: Optional[float] = None
    sodium_mg: Optional[float] = None
    
    vitamin_a_mcg: Optional[float] = None
    vitamin_c_mg: Optional[float] = None
    vitamin_d_mcg: Optional[float] = None
    calcium_mg: Optional[float] = None
    iron_mg: Optional[float] = None
    potassium_mg: Optional[float] = None


class FoodDataset(BaseModel):
    foods: List[FoodNutrition]
