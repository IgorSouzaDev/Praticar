import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from concurrent.futures import ThreadPoolExecutor


def iniciar_navegador():
    opts = Options()
    opts.add_argument("--headless")
    driver = webdriver.Chrome(options=opts)
    wait = WebDriverWait(driver, 10)
    return driver, wait



def extrair_dados():
    lista= []
    driver, wait = iniciar_navegador()
    print('Inicializando extração de livros... ')

    try:
        driver.get("https://books.toscrape.com/")

        names = wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "h3 a")))

        for item in names: 
            
            titulo = item.get_attribute("title")
            preco = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "p.price_color"))).text
            

            lista.append({
                "Titulo": titulo,
                "price": preco
            })

            
            
            
            books = pd.DataFrame(lista)
            #print(df.head())
            books.to_excel("books.xlsx", index=False)
    except Exception as e:
            print("Ocorreu um erro durante a extração de livros:",e)
        
    finally:
            driver.quit()
            print("Finalizando extração de livros... ")
   






def extrair_frases(): 
    frases = []
    driver, wait = iniciar_navegador()
    print('Inicializando extração de frases... ')

    try:
        driver.get("https://quotes.toscrape.com")

        # Aguarda o conteúdo carregar
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "quote")))

        # Título da página
        #print("Título:", driver.title)

        # Texto de um único elemento
        h1 = driver.find_element(By.TAG_NAME, "h1")
        #print("H1:", h1.text)

        # Texto de múltiplos elementos
        citacoes = driver.find_elements(By.CLASS_NAME, "quote")

        for citacao in citacoes:
            # Buscamos o texto e o autor DENTRO de cada bloco (citacao)
            texto = citacao.find_element(By.CLASS_NAME, "text").text
            autor = citacao.find_element(By.CLASS_NAME, "author").text
         
        #    print(f"Autor: {autor}")
        #    print(f"Frase: {texto}")
        #    print("-" * 30)

            frases.append({
                "Autor": autor,
                "Frase": texto
            })

            df = pd.DataFrame(frases)

        df.to_csv("frases.csv", index=False, encoding="utf-8")
        
        df.to_excel("frases.xlsx", index=False)
    except Exception as e:
        print("Ocorreu um erro durante a extração de frases:", e)    
    finally:
       driver.quit()
       print('Finalizando extração de frases... ')


if __name__ == "__main__":
    tarefas = [extrair_dados, extrair_frases]
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        # O executor dispara cada função, e cada uma pede seu driver para a fábrica
        resultados = list(executor.map(lambda f: f(), tarefas))

    print("\nTodos os processos paralelos finalizados!")

