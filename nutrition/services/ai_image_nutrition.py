from decouple import config
import base64
from typing import List
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field

# Estrutura de saída do pydantic
class FoodEstinate(BaseModel):
    item: str = Field(description="Nome do alimento identificado")
    approx_calories: int = Field(description="Estimativa MUITO APROXIMADA de calorias (Kcal)")

class NutritionEstimateOutput(BaseModel):
    estimates: List[FoodEstinate] = Field(description="Lista de estimativas nutricionais")

# Função principal 
def analyze_image_with_vision(image_content: base64):
    try:
        GOOGLE_API_KEY = config('GOOGLE_API_KEY')
        if not GOOGLE_API_KEY:
            raise ValueError("Chave de API do Google não encontrada no .env")
        
        # Inicializando modelo Gemini Vison
        llm = ChatGoogleGenerativeAI(model='gemini-pro-vision', google_api_key=GOOGLE_API_KEY, temperature=0.1)
        # Parser - configuração
        output_parser = PydanticOutputParser(pydantic_object=NutritionEstimateOutput)
        # Definor prompt 
        base64_image = base64.b64decode(image_content).encode('utf-8')
        image_url = f"data:image/jpeg;base64,{base64_image}"
        prompt = ChatPromptTemplate.from_messages([
            ("user", [
                {"type": "text",
                 "text": "Identifique os alimentos principais na imagem e estime MUITO APROXIMADAMNETE suas calorias (Kcal)"},
                {"type": "image_url",
                 "image_url": image_url},
            ])
        ]).partial(format_instructions=output_parser.get_format_instructions())
        # Criando chain
        chain = prompt | llm | output_parser
        result = chain.invoke({})
        return result.dict()
    
    except Exception as e:
        error_details = str(e)
        return {"error": f"Erro na IA Vision: {error_details}"}
