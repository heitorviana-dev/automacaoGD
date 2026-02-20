import time
import io

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from drive_config import config
from googleapiclient.http import MediaIoBaseDownload

def main():

  try:
    creds = config()
    
    ## Local onde serão realizadas as operações com o google drive
    try:
      ## Inicializa o client
      service = build("drive", "v3", credentials=creds)
      
      ## Função para listar pastar do drive
      def listar_pastas():
        results = service.files().list(
          q="mimeType='application/vnd.google-apps.folder'",
          pageSize=10,
          fields="files(id, name)"
        ).execute()
        
        return results.get("files", [])
      
      ## Função para buscar pasta específica do drive
      def buscar_pasta(folderId):
        result = service.files().get(
          fileId=folderId,
          fields="id, name, mimeType, parents, createdTime"
        ).execute()
        
        return result

      ## Função para fazer export do arquivo
      def export_file_csv(file_id, file_name):
        try:
          file = io.BytesIO()
          
          # Se for Google Sheets, exportar como CSV
          request = service.files().export_media(
            fileId=file_id,
            mimeType="text/csv"
          )

          downloader = MediaIoBaseDownload(file, request)
          done = False
          
          while done is False:
            status, done = downloader.next_chunk()
            print(f"Download {int(status.progress() * 100)}.")
            
          # Salvar o arquivo em disco
          caminho_arquivo = f"./downloads/{file_name}.csv"
          with open(caminho_arquivo, 'wb') as f:
            f.write(file.getvalue())
          
          print(f"Arquivo salvo em: {caminho_arquivo}")
          return caminho_arquivo

        except HttpError as error:
          print(f"An error occurred: {error}")
          file = None

        # return file.getvalue()
      
      ## Função para listar arquivos de uma pasta dado o id dela
      def listar_arquivos_pasta(folderId):
        query = f"'{folderId}' in parents"
        results = service.files().list(
          q=query,
          pageSize=10,
          fields="files(id, name, modifiedTime)"
        ).execute()
        
        return results.get("files", [])
      
      ## A ideia aqui é comparar os arquivos a cada 5 min, verificando se algum arquivo foi alterado, removido ou se um novo arquivo foi adicionado
      filesPast = []
      
      while True:
        ## Colocar o id no env
        filesNew = listar_arquivos_pasta("1MzuYKAVi-5PH55OPuy5i01enG8Oljyah")
        if filesPast == []:
          filesPast = filesNew
          print("filesPast vazio, preenchendo.")
        else:
          '''
          Verificar se algum arquivo foi adicionado, removido ou atualizado
          '''
          for fileNew in filesNew:
            if fileNew not in filesPast:
              print(f"Arquivo google sheets modificado: {fileNew['name']}")
              
              ## Baixar e salvar o arquivo
              caminho = export_file_csv(fileNew['id'], fileNew['name'])
              
              if caminho:
                print("Pronto para processar!")
                ## Futura chamada do processor.py
                
              filesPast = filesNew
              ## Aqui será feito o download do arquivo novo em csv e encaminhado para o processor.py
              
          print("Nenhum arquivo novo!")
        time.sleep(5)
          
    except HttpError as error:
      # TODO(developer) - Handle errors from drive API.
      print(f"An error occurred: {error}")

  except HttpError as error:
    # TODO(developer) - Handle errors from drive API.
    print(f"Um erro ocorreu durante a config: {error}")

if __name__ == "__main__":
  main()