from ..schemas.chat import ChatRecipe


RECIPES = (
    ChatRecipe(
        id="limonada-menta",
        name="Limonada con menta",
        ingredients=("30 ml de jugo de limón", "150 ml de agua con gas", "Menta fresca", "Hielo",
                     "Almíbar a gusto"),
        instructions="Mezclá el limón con el almíbar en un vaso con hielo. Completá con agua con gas y menta.",
        is_alcoholic=False,
    ),
    ChatRecipe(
        id="spritz-naranja",
        name="Spritz de naranja sin alcohol",
        ingredients=("70 ml de jugo de naranja", "90 ml de agua con gas", "Una rodaja de naranja", "Hielo"),
        instructions="Serví el jugo y el agua con gas en un vaso con hielo. Mezclá suavemente y agregá la rodaja.",
        is_alcoholic=False,
    ),
    ChatRecipe(
        id="mojito-sin-alcohol",
        name="Mojito sin alcohol",
        ingredients=("30 ml de jugo de lima", "15 ml de almíbar", "Menta fresca", "Agua con gas", "Hielo"),
        instructions="Mezclá suavemente la menta con la lima y el almíbar. Agregá hielo y agua con gas.",
        is_alcoholic=False,
    ),
    ChatRecipe(
        id="gin-tonica",
        name="Gin tonic",
        ingredients=("45 ml de gin", "120 ml de agua tónica", "Una rodaja de lima", "Hielo"),
        instructions="Llená un vaso con hielo, agregá el gin y la tónica. Mezclá suavemente y añadí la lima.",
        is_alcoholic=True,
    ),
    ChatRecipe(
        id="mojito",
        name="Mojito",
        ingredients=("45 ml de ron blanco", "30 ml de jugo de lima", "15 ml de almíbar", "Menta fresca",
                     "Agua con gas", "Hielo"),
        instructions="Mezclá la menta, la lima y el almíbar. Incorporá el ron, el hielo y un poco de agua con gas.",
        is_alcoholic=True,
    ),
)
