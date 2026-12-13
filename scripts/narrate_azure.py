"""Azure REST TTS. Segredos apenas em memória/ambiente; WAVs locais reutilizáveis.
Execute build_hyperframes.py antes. Sem credenciais: falha sem pedidos de rede.
"""
import argparse,getpass,json,os,re,urllib.request,urllib.error,wave,io,sys
import ssl,subprocess,socket
from pathlib import Path
from xml.sax.saxutils import escape
P=Path(__file__).resolve().parents[1]/'video-hyperframes'
a=argparse.ArgumentParser();a.add_argument('--voice',default='pt-BR-FranciscaNeural');a.add_argument('--configure',action='store_true');a.add_argument('--sample',action='store_true');args=a.parse_args()
key=os.getenv('SPEECH_KEY','').strip();region=os.getenv('SPEECH_REGION','').strip()
if args.configure:
 region=input('Região do recurso Speech (por exemplo, brazilsouth): ').strip();key=getpass.getpass('Chave Speech (oculta, não será guardada): ').strip()
if not key or not re.fullmatch(r'[a-z0-9-]+',region):sys.exit('Azure pendente. Defina SPEECH_KEY/SPEECH_REGION ou use --configure. Não coloque chaves no repositório.')
if not re.fullmatch(r'pt-BR-[A-Za-z0-9:-]+',args.voice):sys.exit('Escolha uma voz pt-BR válida.')
# Python de python.org pode não herdar os certificados do macOS. Acrescenta
# certificados públicos dos porta-chaves do sistema, sem ler chaves privadas.
# A verificação da cadeia e do nome do servidor continua obrigatória.
context=ssl.create_default_context()
if sys.platform=='darwin':
 for keychain in ['/System/Library/Keychains/SystemRootCertificates.keychain','/Library/Keychains/System.keychain']:
  if not Path(keychain).exists():continue
  try:
   certificates=subprocess.run(['/usr/bin/security','find-certificate','-a','-p',keychain],capture_output=True,text=True,timeout=15,check=True)
   if certificates.stdout.strip():context.load_verify_locations(cadata=certificates.stdout)
  except (OSError,subprocess.SubprocessError,ssl.SSLError):
   pass  # As raízes padrão continuam activas; nunca desactivar a validação.
scenes=json.loads((P/'storyboard.json').read_text())['scenes']
if args.sample:scenes=[dict(id='amostra',narration='Em Luanda, este projeto estuda as partículas finas no ar. Podemos antecipar a concentração uma, três ou seis horas depois?')]
for scene in scenes:
 target=P/'assets'/f'{scene["id"]}.wav'
 if target.exists():print(scene['id']+': WAV existente; não será cobrado novamente.');continue
 ssml=f'<speak version="1.0" xml:lang="pt-BR"><voice name="{escape(args.voice)}"><prosody rate="-5%">{escape(scene["narration"])}</prosody></voice></speak>'
 request=urllib.request.Request(f'https://{region}.tts.speech.microsoft.com/cognitiveservices/v1',data=ssml.encode(),headers={'Ocp-Apim-Subscription-Key':key,'Content-Type':'application/ssml+xml','X-Microsoft-OutputFormat':'riff-24khz-16bit-mono-pcm','User-Agent':'PM25-academic-video'},method='POST')
 try:
  with urllib.request.urlopen(request,timeout=90,context=context) as response:data=response.read()
  with wave.open(io.BytesIO(data),'rb') as w:
   if not w.getnframes():raise ValueError('WAV vazio')
 except urllib.error.HTTPError as e:
  hints={400:'Confira a voz escolhida e o suporte a síntese no recurso.',401:'Confira se a chave pertence ao recurso Speech da região indicada.',403:'Confira permissões, acesso de rede e estado da assinatura/recurso.',429:'Quota ou limite de pedidos atingido; confira o escalão no Azure.'}
  sys.exit(f'Azure devolveu HTTP {e.code}. '+hints.get(e.code,'Verifique o estado do serviço e tente novamente mais tarde.')+' Nenhuma chave foi exibida.')
 except urllib.error.URLError as e:
  if isinstance(e.reason,ssl.SSLCertVerificationError):
   sys.exit('Falha TLS: o Python não conseguiu validar o certificado do Azure. Confira os certificados do macOS/Python e eventual proxy da rede. A validação não foi desactivada. Não é um erro de formato WAV.')
  if isinstance(e.reason,(TimeoutError,socket.timeout)):
   sys.exit('Tempo de ligação ao Azure esgotado. Confira a rede antes de repetir; o pedido pode ter sido processado pelo serviço.')
  sys.exit('Falha de ligação ao Azure ('+type(e.reason).__name__+'). Confira internet, DNS, proxy e região. Nenhum WAV foi guardado.')
 except (TimeoutError,socket.timeout):sys.exit('Tempo de resposta esgotado. O pedido pode ter sido processado; confira o consumo antes de repetir.')
 except (ValueError,wave.Error,EOFError):sys.exit('O Azure respondeu, mas o conteúdo não é um WAV PCM válido. Nenhum ficheiro foi guardado.')
 except OSError:sys.exit('Falha de rede/TLS ao ler a resposta do Azure. Nenhum WAV foi guardado; nenhuma chave foi exibida.')
 target.write_bytes(data);target.with_suffix('.voice.json').write_text(json.dumps({'provider':'Azure Speech','voice':args.voice,'locale':'pt-BR'},indent=2));print(scene['id']+': áudio gerado.')
print('Execute python3 scripts/build_hyperframes.py para recalcular a montagem com as durações reais.')
