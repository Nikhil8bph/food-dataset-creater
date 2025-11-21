import pytest
from src.models import FoodNutrition, FoodDataset


def test_food_nutrition_creation():
    """Test FoodNutrition model creation"""
    food = FoodNutrition(
        name="Apple",
        calories=52.0,
        protein=0.3,
        carbs=14.0,
        fats=0.2,
        unit="100g"
    )
    
    assert food.name == "Apple"
    assert food.calories == 52.0
    assert food.protein == 0.3
    assert food.carbs == 14.0
    assert food.fats == 0.2
    assert food.unit == "100g"


def test_food_dataset_creation():
    """Test FoodDataset model creation"""
    foods = [
        FoodNutrition(
            name="Apple",
            calories=52.0,
            protein=0.3,
            carbs=14.0,
            fats=0.2,
            unit="100g"
        ),
        FoodNutrition(
            name="Banana",
            calories=89.0,
            protein=1.1,
            carbs=23.0,
            fats=0.3,
            unit="100g"
        )
    ]
    
    dataset = FoodDataset(foods=foods)
    assert len(dataset.foods) == 2
    assert dataset.foods[0].name == "Apple"
    assert dataset.foods[1].name == "Banana"


def test_food_nutrition_validation():
    """Test FoodNutrition model validation"""
    with pytest.raises(ValueError):
        FoodNutrition(
            name="",  # Empty name should fail
            calories=52.0,
            protein=0.3,
            carbs=14.0,
            fats=0.2,
            unit="100g"
        )