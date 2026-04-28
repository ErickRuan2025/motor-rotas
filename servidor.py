from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
# O CORS permite que o seu index.html acesse este servidor
CORS(app) 

@app.route('/otimizar', methods=['POST'])
def otimizar_rota():
    # Recebe a lista de endereços/coordenadas do seu aplicativo
    dados = request.json
    paradas = dados.get('paradas', [])

    if len(paradas) < 2:
        return jsonify({"erro": "Precisa de pelo menos 2 pontos (origem e destino)."}), 400

    # Monta a estrutura que o mapa gratuito (OSRM) entende: longitude,latitude;longitude,latitude...
    coordenadas_str = ";".join([f"{p['lng']},{p['lat']}" for p in paradas])
    
    # URL mágica que resolve o problema das múltiplas paradas (o Problema do Caixeiro Viajante)
    # roundtrip=false significa que você não precisa voltar pro ponto de partida no final
    # source=first fixa a sua localização atual como o ponto de partida
    url = f"https://router.project-osrm.org/trip/v1/driving/{coordenadas_str}?roundtrip=false&source=first"

    try:
        resposta = requests.get(url)
        dados_osrm = resposta.json()

        if dados_osrm.get('code') != 'Ok':
            return jsonify({"erro": "O servidor de mapas falhou ao calcular a rota."}), 500

        # Pega a ordem ideal calculada pelo motor
        waypoints = dados_osrm['waypoints']
        waypoints_ordenados = sorted(waypoints, key=lambda x: x['waypoint_index'])
        
        # Cria a nova lista já na ordem certa para o motoboy seguir
        nova_ordem = []
        for wp in waypoints_ordenados:
            nova_ordem.append({
                "lat": wp['location'][1],
                "lng": wp['location'][0]
            })

        return jsonify({"paradas_otimizadas": nova_ordem})

    except Exception as e:
        return jsonify({"erro": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)