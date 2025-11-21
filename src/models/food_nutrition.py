from typing import List
from pydantic import BaseModel, Field


class FoodNutrition(BaseModel):
    name: str = Field(description="Name of the food item")
    calories: float = Field(description="Calories per 100g or 100ml")
    protein: float = Field(description="Protein in grams")
    carbs: float = Field(description="Carbohydrates in grams")
    fats: float = Field(description="Fats in grams")
    unit: str = Field(description="Unit of measurement (100g or 100ml)")


class FoodDataset(BaseModel):
    foods: List[FoodNutrition]