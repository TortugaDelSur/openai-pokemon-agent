import requests, os, json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key= os.getenv("OPENAI_API_KEY"))

def getPokemon(pokemon):
    url = f"https://pokeapi.co/api/v2/pokemon/{pokemon}"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        poke_info = {
            "name":data["name"],
            "weight":data["weight"]
        }
        cont = 0
        for i in data["types"]:
            poke_info[f"type_{cont+1}"] = data["types"][cont]["type"]["name"]
            cont += 1
        return poke_info
    
tools = [
    {
        "type":"function",
        "function":{
            "name":"getPokemon",
            "description":"""Usa esta funcion cuando el usuario pida algun pokemon,peso o el tipo. 
                              La entrada puede ser el nombre del pokemon o su pokeid.Solo usa las funciones
                              como tu fuente de informacion.""",
            "parameters":{
                "type":"object",
                "properties":{
                    "pokemon":{
                        "type":"string",
                        "description":"El nombre del pokemon, ej: Lapras"
                    }
                },
                "required":["pokemon"]
            }
        }
    }
]

messages=[
        {"role":"system","content":"eres un profesor pokemon"},
        #Se puede cambiar el pokemon por el id y viceversa
        {"role":"user","content":"trame la informacion del pokemon Lapras"}  
    ]
response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=messages,
    tools=tools,
    tool_choice="auto"
)
messages.append(response.choices[0].message)
tool_calls = response.choices[0].message.tool_calls
if tool_calls:
    print(f"La Ia quiere usar la funcion {tool_calls[0].function.name}")
    print(f"La Ia usara el siguiente argumento: {tool_calls[0].function.arguments}")
    for tool_call in tool_calls:
        function_name = tool_call.function.name
        args = json.loads(tool_call.function.arguments)
        results = getPokemon(args.get("pokemon"))
        messages.append({
            "tool_call_id": tool_call.id,
            "role": "tool",
            "name":function_name,
            "content":json.dumps(results)
        })
    second_response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )
    print(second_response.choices[0].message.content)