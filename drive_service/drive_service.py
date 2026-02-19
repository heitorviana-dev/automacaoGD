import time

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from drive_config import config
from googleapiclient.http import MediaFileUpload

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
        files = listar_arquivos_pasta("1qTcQ4izEsTjSBARK1WsL6EbFRBuTW7w4")
        if filesPast == []:
          filesPast = files
        else:
          '''
          Verificar se algum arquivo foi adicionado, removido ou atualizado
          '''
          
    except HttpError as error:
      # TODO(developer) - Handle errors from drive API.
      print(f"An error occurred: {error}")

  except HttpError as error:
    # TODO(developer) - Handle errors from drive API.
    print(f"Um erro ocorreu durante a config: {error}")

if __name__ == "__main__":
  main()