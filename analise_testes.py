import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def analisar_resultados():
    """
    Lê os dados de performance do diretório 'data', consolida os resultados
    e gera gráficos comparativos.
    """
    data_dir = 'data'
    output_dir = 'graficos'
    
    # Cria o diretório para salvar os gráficos, se não existir
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    all_data = []

    print("Iniciando a leitura dos arquivos CSV...")
    # Itera sobre todos os arquivos no diretório de dados
    for filename in os.listdir(data_dir):
        if filename.endswith('.csv'):
            try:
                # Extrai os parâmetros do nome do arquivo
                parts = filename.replace('.csv', '').split('-')
                usuarios = int(parts[0])
                linguagem = parts[1].capitalize()
                cache_status = "Com Cache" if parts[2] == 'cache' else "Sem Cache"

                # Lê o arquivo CSV
                filepath = os.path.join(data_dir, filename)
                df = pd.read_csv(filepath)

                # Filtra para obter apenas a linha da requisição principal (não a agregada)
                request_data = df[df['Name'] == '/?url=[url]']

                if not request_data.empty:
                    # Extrai as métricas importantes
                    median = request_data['Median Response Time'].iloc[0]
                    average = request_data['Average Response Time'].iloc[0]
                    p95 = request_data['95%'].iloc[0]

                    all_data.append({
                        'Usuários': usuarios,
                        'Linguagem': linguagem,
                        'Cache': cache_status,
                        'Tempo Mediano (ms)': median,
                        'Tempo Médio (ms)': average,
                        'Percentil 95 (ms)': p95
                    })
            except Exception as e:
                print(f"Erro ao processar o arquivo {filename}: {e}")

    if not all_data:
        print("Nenhum dado foi processado. Verifique o diretório 'data' e o formato dos arquivos.")
        return

    # Cria um DataFrame do Pandas com todos os dados consolidados
    results_df = pd.DataFrame(all_data)
    results_df = results_df.sort_values(by=['Usuários', 'Linguagem', 'Cache'])

    print("\nDataFrame consolidado criado com sucesso:")
    print(results_df)

    # --- Início da Geração de Gráficos ---
    print("\nGerando gráficos...")
    sns.set_theme(style="whitegrid")

    # Gráfico 1: Comparativo de Linguagens sob Carga Máxima (1000 Usuários)
    plt.figure(figsize=(10, 6))
    max_load_df = results_df[results_df['Usuários'] == 1000]
    sns.barplot(data=max_load_df, x='Linguagem', y='Tempo Mediano (ms)', hue='Cache')
    plt.title('Desempenho Mediano sob Carga Máxima (1000 Usuários Virtuais)', fontsize=16)
    plt.xlabel('Linguagem da API', fontsize=12)
    plt.ylabel('Tempo de Resposta Mediano (ms)', fontsize=12)
    plt.legend(title='Estado do Cache')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '1_comparativo_carga_maxima.png'))
    plt.close()

    # Gráfico 2: Escalabilidade - Como o tempo de resposta aumenta com os usuários
    plt.figure(figsize=(12, 7))
    sns.lineplot(data=results_df, x='Usuários', y='Tempo Mediano (ms)', hue='Linguagem', style='Cache', marker='o')
    plt.title('Escalabilidade: Tempo de Resposta Mediano vs. Carga de Usuários', fontsize=16)
    plt.xlabel('Número de Usuários Virtuais', fontsize=12)
    plt.ylabel('Tempo de Resposta Mediano (ms)', fontsize=12)
    plt.xscale('log') # Escala logarítmica é ótima para 10, 100, 1000
    plt.xticks(ticks=[10, 100, 1000], labels=['10', '100', '1000'])
    plt.legend(title='Configuração')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '2_escalabilidade_por_carga.png'))
    plt.close()

    # Gráfico 3: Análise de Latência - Média vs. Percentil 95
    # Este gráfico mostra o "pior caso" para os usuários
    melted_df = results_df.melt(
        id_vars=['Usuários', 'Linguagem', 'Cache'],
        value_vars=['Tempo Médio (ms)', 'Percentil 95 (ms)'],
        var_name='Métrica',
        value_name='Tempo de Resposta (ms)'
    )
    g = sns.catplot(data=melted_df, x='Linguagem', y='Tempo de Resposta (ms)',
                    hue='Métrica', col='Usuários', row='Cache',
                    kind='bar', height=5, aspect=0.8)
    g.fig.suptitle('Análise de Latência: Tempo Médio vs. Percentil 95', y=1.03, fontsize=16)
    g.set_axis_labels("Linguagem da API", "Tempo de Resposta (ms)")
    g.set_titles("Cache: {row_name} | Usuários: {col_name}")
    g.legend.set_title("Métrica")
    plt.tight_layout(rect=[0, 0, 1, 0.97])
    plt.savefig(os.path.join(output_dir, '3_analise_latencia_p95.png'))
    plt.close()
    
    print(f"\nGráficos salvos com sucesso no diretório: '{output_dir}'")


if __name__ == '__main__':
    analisar_resultados()
