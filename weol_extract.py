import requests
import datetime as dt
import pandas as pd
import os
import zipfile
from pathlib import Path

def retornarev(d):
    d = dt.datetime(d.year, d.month, d.day, 0, 0)
    t = dt.timedelta((12 - d.weekday()) % 7)
    ini_prox = d + t if t.days != 0 else d + t + dt.timedelta(7)
    fim_atual = ini_prox - dt.timedelta(1)
    ini_atual = fim_atual - dt.timedelta(6)
    if ini_atual.month != fim_atual.month:
        rv = 0
        mes = fim_atual.month
        ano = fim_atual.year
    else:
        i = ini_atual
        mes = i.month
        ano = i.year
        while (i - dt.timedelta(7)).month == i.month:
            mes = i.month
            ano = i.year
            i = i - dt.timedelta(7)
        if i.day != 1:
            i = i - dt.timedelta(7)
        rv = 0
        while not i <= d <= i + dt.timedelta(6):
            rv += 1
            i += dt.timedelta(7)
    mes = str(mes)
    if len(mes) == 1:
        mes = "0" + mes
    return rv, mes, ano

def looks_like_zip(content: bytes) -> bool:
    # Assinaturas ZIP comuns
    return content.startswith(b"PK\x03\x04") or content.startswith(b"PK\x05\x06") or content.startswith(b"PK\x07\x08")

def extract_zip_preserving_all(zip_path: Path, dest_dir: Path) -> None:
    """
    Extrai o ZIP diretamente no dest_dir, preservando toda a estrutura
    do deck que vem dentro do ZIP. Não apaga nada existente.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zf:
        # Extração direta (mantém tudo do deck, inclusive diretório raiz do zip)
        zf.extractall(dest_dir)

# ====================== CONFIG ======================
# intervalo (um dia só, igual ao seu exemplo)
data_ini = dt.datetime(2025, 10, 26)
data_fim = data_ini
dtrange = pd.date_range(start=data_ini, end=data_fim)

# onde salvar o .zip baixado (pasta de trabalho/cache)
download_dir = "/home/danieldcs/weol/CWeol/test"
os.makedirs(download_dir, exist_ok=True)

# pasta final onde o deck será extraído
DEST_DIR = Path("/home/danieldcs/weol/CWeol/Deck_Base")

# Cole aqui o header Cookie do *request .zip* (deve conter FedAuth e rtFa)
cookie = r"_hjSessionUser_3310976=eyJpZCI6IjgxYjY3NmE3LTc5NzMtNTYzMi05ZWQxLTYxZDk5OTIzNWJjYyIsImNyZWF0ZWQiOjE3NTQzMjg1MDM4NTMsImV4aXN0aW5nIjp0cnVlfQ==; _hjSessionUser_3354300=eyJpZCI6ImNlZmQ4MmM0LTcyOWYtNTNjNC04OWY2LTc3NDM3MDM0YmU0OCIsImNyZWF0ZWQiOjE3NTQzMzQzMTgxNjQsImV4aXN0aW5nIjp0cnVlfQ==; _hjSessionUser_2430125=eyJpZCI6ImFlNWI2NGQ4LTc0MjctNWE2ZC04OWI4LTc5ZWM5YzE2NDU3OCIsImNyZWF0ZWQiOjE3NDgyNjc4Mzc0ODEsImV4aXN0aW5nIjp0cnVlfQ==; _ga_7W6Q48M8D6=GS2.1.s1755545135$o3$g1$t1755545157$j38$l0$h0; _ga_TNJYC613T4=GS2.1.s1755545135$o3$g1$t1755545157$j38$l0$h0; _ga_EFSJ19QBE0=GS2.1.s1755545135$o3$g1$t1755545976$j60$l0$h0; _ga_C15EDMCNJZ=GS2.3.s1758745697$o4$g1$t1758745735$j22$l0$h0; _ga_B5PN6J7SQB=deleted; _gid=GA1.3.447772887.1761567938; WSS_FullScreenMode=false; .ONSAUTH_PROD_JWT_SSO=eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2lkIiA6ICJsSG5hSy1ZNXhaZnVIdTFsd3FET0JaQjdtT0hRZHFiWG5rVG9DeEZ6dTd3In0.eyJleHAiOjE3NjE2NzY1NTksImlhdCI6MTc2MTY3Mjk1OSwiYXV0aF90aW1lIjoxNzYxNTY3OTQ2LCJqdGkiOiIyOGIzZTg5My00MDVjLTQxMTYtYTE4MC1kZmVkYTc0OTJlMGQiLCJpc3MiOiJodHRwczovL3Nzby5vbnMub3JnLmJyL2F1dGgvcmVhbG1zL09OUyIsImF1ZCI6IkZFREVSQVRJT04iLCJzdWIiOiJlYjYzMjRkZi0xNjJkLTRjNjYtYjZlYi1kNjRiOGM2NzBjMTkiLCJ0eXAiOiJCZWFyZXIiLCJhenAiOiJGRURFUkFUSU9OIiwibm9uY2UiOiI2Mzg5NzI2OTc1OTAyNTE3MzQuWlRBNU5ERTVNMkV0TkdFNE5TMDBOMkl4TFdFelkyVXRNVEF4T1RZd01tVTVZVEl5WlRrMk5HSXpNelV0TlRGaFlTMDBZekZoTFRoaVkyUXROMk5qTUdFNVpERmxZbUkwIiwic2Vzc2lvbl9zdGF0ZSI6IjI2ZTA1YTc3LWRlOTktNDczNC1hM2Q1LTc1NzZhMWRhYmU4NCIsInNjb3BlIjoib3BlbmlkIGVtYWlsIHByb2ZpbGUgT05TIiwic2lkIjoiMjZlMDVhNzctZGU5OS00NzM0LWEzZDUtNzU3NmExZGFiZTg0IiwidGlwbyI6IkV4dGVybm8iLCJlbWFpbF92ZXJpZmllZCI6ZmFsc2UsIm5hbWUiOiJEYW5pZWwgIENhcmxvcyBTb3V6YSBTYW50b3MiLCJsb2dpbnBvcCI6ImRjc0BjZW50cmFsZW5lcmdpYS5jb20iLCJwcmVmZXJyZWRfdXNlcm5hbWUiOiJkY3NAY2VudHJhbGVuZXJnaWEuY29tIiwiZ2l2ZW5fbmFtZSI6IkRhbmllbCIsImZhbWlseV9uYW1lIjoiIENhcmxvcyBTb3V6YSBTYW50b3MiLCJlbWFpbCI6ImRjc0BjZW50cmFsZW5lcmdpYS5jb20iLCJwcmltYXJ5c2lkIjoiUy0xLTktMTA4OTA1OTUwMy0xNzExMDAyMzc5LTE4MDI3NjE0OTYifQ.ctNBzW20f5AbGb25GYQXi76Bi9Rcd_ZrDiLMchH_52hy71Du_aYc1nE94UxBOCrf_jsZyXiVExuiYpl3Uy49kV8uT_jqzJOb2m-wHpLnIY_G1UV6mVPz4b18HDvTusuHnLJ5f3uDU4ES-8EB3DydX6GvdVn9yNWWv0MNVl5vN3MUzS_8yHjwiYM2lS26oSxB-ER2pQ2UHiJPaslAs8YSB05QrdamC577YOpBdNzQfRSC9NKr-MQRL6rgMc9Jz0N1EgBi36_rIbeVhYJ4FWS8PKVCB0knAn8jh34OCZH9tu2p1UXH_Y-I6Mhuaz52bfqA2mIXxvgYnH-KtO7SXUiHBg; FedAuth=77u/PD94bWwgdmVyc2lvbj0iMS4wIiBlbmNvZGluZz0idXRmLTgiPz48U1A+MMe5LnR8cG9wZmVkZXJhdGlvbnByb3ZpZGVyfGRjc0BjZW50cmFsZW5lcmdpYS5jb20sMMe5LnR8cG9wZmVkZXJhdGlvbnByb3ZpZGVyfGRjc0BjZW50cmFsZW5lcmdpYS5jb20sMTM0MDY1Nzg1NTk5MjYwNzE1LFRydWUsVDlYSFd4ZVNtOGlKRGVlbUZkSVZhbDNYaWxaRVh5akZNN1h3K0E1czJCa2JmRlJ6cmVXZTZranNkWGx4OEJVc2pWZEo4akJ3UWlQSVR0ckQ3WEgxOWk0b0hqeFJhWnA1WlJSdjFqaDc2Y0M1MHdlejBuOVF2NEp3VHc4TUs3T002SFFxTVp0SEFlZEpibjRLWEdtTGZIQm9wa0ZDdlN2d3J1Y1NoSEgzY3lndFlTLzBmZlp4ZFU0UnFEOWRNeUk1K1VQSWRQbXg0dkE4MCt4WVFZdXZPdHI0eDIzVEZPQlYvQTBUeWtjS1lPelJwckRINW45cm5aZ2tGVlFoODk3MW41YzV2STJRUWx6UTl3MFNha09Nc2N4UmNmaHJOcGlCYyttMWFBbjBFbjZveDVHV0VybklKSEdQSUs0blBmK055cGxXVGJIb1krcEpjL2pTV3BqZTNRPT0saHR0cHM6Ly9zaW50ZWdyZS5vbnMub3JnLmJyLzwvU1A+; _hjSession_3354300=eyJpZCI6ImEyYmM4Mjk2LWMxNGYtNDE4MS05MzViLWRlYWE2NzEyNDZjMSIsImMiOjE3NjE2NzI5NTI3NjMsInMiOjAsInIiOjAsInNiIjowLCJzciI6MCwic2UiOjAsImZzIjowLCJzcCI6MH0=; .ONSAUTH_PROD=874B3A4B75727B31743E3F0CFC950F5004BFFE70734F39A80E4628242AD0D2079F08DF4409170FE6CBE6F04D8EB086C8EC0BEEE161082C28B5A8411C8DE763298D5E670F293EE826D4F40EB574462B07640702B35DE9974D3B0025B6220B497267118D66630B5A3480B0C47B44BDA03569049880CD604666A48E7D2369B4BF84F6F32596BD7754208C6CD5ADF06D9650DB43B26B; ons_concordo_termos_sintegre=true; _gat_gtag_UA_138698309_1=1; ADRUM=s=1761673011753&r=https%3A%2F%2Fsintegre.ons.org.br%2F%3F0; ADRUM_BTa=R:28|g:67a22ed3-ffbe-4b2c-bcb7-cff1399704f8|n:ons-prod1_1a9046aa-1ac3-4ae9-a459-a3f5b5d59a3d; SameSite=None; ADRUM_BT1=R:28|i:110846|e:350; _ga=GA1.3.1863825883.1748267837; _ga_B5PN6J7SQB=GS2.1.s1761672946$o70$g1$t1761673014$j57$l0$h0; NSC_ESNS=05b45d70-ff3a-1900-9678-005056bb4281_1209382508_0752746333_00000000000095129035"
# ====================================================

status = []

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/127 Safari/537.36",
    "Accept": "application/zip,application/octet-stream,/;q=0.8",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8",
    "Cookie": cookie
})

for d in dtrange[::-1]:
    yyyymmdd = d.strftime("%Y%m%d")
    file_weol = f"Deck_PrevMes_{yyyymmdd}.zip"

    url_direct = f"https://sintegre.ons.org.br/sites/8/103/105/Produtos/785/{file_weol}"
    url_viewer = ("https://sintegre.ons.org.br/Paginas/servicos/viewdocs.aspx"
                  f"?UrlDocumento={url_direct}")

    print(f"{dt.datetime.now()} dia:{d.strftime('%Y-%m-%d')} ----- link direto: {url_direct}")

    zip_path = Path(download_dir) / file_weol.lower()
    if zip_path.exists():
        print("ZIP já existe localmente, seguindo para extração...")
        try:
            extract_zip_preserving_all(zip_path, DEST_DIR)
            print(f"extração concluída em {DEST_DIR}")
            status.append({"data": d, "link": str(zip_path), "resultado": "extraído (arquivo já existia)"})
        except Exception as e:
            print(f"Falha ao extrair ZIP existente: {e}")
            status.append({"data": d, "link": str(zip_path), "resultado": f"falha ao extrair: {e}"})
        continue

    # 1) tenta download direto (com Referer da página viewer)
    headers_direct = {"Referer": "https://sintegre.ons.org.br/Paginas/servicos/viewdocs.aspx"}
    resp = session.get(url_direct, headers=headers_direct, timeout=(10, 120), allow_redirects=True)

    ok = False
    if resp.status_code == 200:
        content = resp.content
        if (int(resp.headers.get("Content-Length", "0")) > 1_000_000) or looks_like_zip(content):
            with open(zip_path, "wb") as f:
                f.write(content)
            print(f"download concluído (direto): {len(content)/1000:.1f} kB")
            try:
                extract_zip_preserving_all(zip_path, DEST_DIR)
                print(f"extração concluída em {DEST_DIR}")
                status.append({"data": d, "link": url_direct, "resultado": "download+extração (direto)"})
            except Exception as e:
                print(f"Falha ao extrair ZIP: {e}")
                status.append({"data": d, "link": url_direct, "resultado": f"baixado mas falha ao extrair: {e}"})
            ok = True
        else:
            print("200 mas não parece ZIP (provável login/HTML). Tentando via viewer...")

    if ok:
        continue

    # 2) fallback via viewer
    print(f"Tentando via viewer: {url_viewer}")
    headers_view = {"Referer": "https://sintegre.ons.org.br/Paginas/servicos/Forms/AllItems.aspx"}
    resp2 = session.get(url_viewer, headers=headers_view, timeout=(10, 120), allow_redirects=True)

    if resp2.status_code == 200:
        content2 = resp2.content
        if (int(resp2.headers.get("Content-Length", "0")) > 1_000_000) or looks_like_zip(content2):
            with open(zip_path, "wb") as f:
                f.write(content2)
            print(f"download concluído (viewer): {len(content2)/1000:.1f} kB")
            try:
                extract_zip_preserving_all(zip_path, DEST_DIR)
                print(f"extração concluída em {DEST_DIR}")
                status.append({"data": d, "link": url_viewer, "resultado": "download+extração (viewer)"})
            except Exception as e:
                print(f"Falha ao extrair ZIP: {e}")
                status.append({"data": d, "link": url_viewer, "resultado": f"baixado mas falha ao extrair: {e}"})
        else:
            if "text/html" in resp2.headers.get("Content-Type", ""):
                print("Cookie insuficiente/expirado (recebi HTML de login).")
                status.append({"data": d, "link": url_viewer, "resultado": "Cookie insuficiente/expirado"})
            else:
                print(f"Falha no download (viewer). size={len(content2)/1000:.1f} kB")
                status.append({"data": d, "link": url_viewer,
                               "resultado": f"Falha (viewer) size={len(content2)/1000:.1f}kB"})
    else:
        print(f"HTTP {resp2.status_code} no viewer")
        status.append({"data": d, "link": url_viewer, "resultado": f"HTTP {resp2.status_code} (viewer)"})