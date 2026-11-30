# Aula 11 - automatiza os passos 3 a 19 (infra, compose, usuario repl e replicacao).
# Uso: coloque este arquivo e o compose.yaml na mesma pasta e execute no PowerShell:
#   .\configurar-replicacao.ps1
# Senhas abaixo sao didaticas (somente laboratorio local).

$infra   = $PSScriptRoot
$rootPwd = 'root_lab_2026'

function Falhar($msg) { Write-Host "ERRO: $msg" -ForegroundColor Red; exit 1 }

# Passo 3 - pasta infra e compose.yaml
New-Item -ItemType Directory -Force $infra | Out-Null
$origem  = Join-Path $PSScriptRoot 'compose.yaml'
$destino = Join-Path $infra 'compose.yaml'
if (-not (Test-Path $origem)) { Falhar "compose.yaml nao encontrado em $PSScriptRoot" }
if ((Resolve-Path $origem).Path -ne (Resolve-Path $destino -ErrorAction SilentlyContinue).Path) {
    Copy-Item $origem $destino -Force
}
Set-Location $infra
Write-Host "Pasta de trabalho: $(Get-Location)"

# Passo 2 - Docker e Compose
docker version | Out-Null;          if ($LASTEXITCODE -ne 0) { Falhar 'Docker indisponivel. Abra o Docker Desktop (Passo 1).' }
docker compose version | Out-Null;  if ($LASTEXITCODE -ne 0) { Falhar 'Docker Compose v2 indisponivel.' }

# Passos 10 a 12 - validar, baixar e subir
docker compose config | Out-Null;   if ($LASTEXITCODE -ne 0) { Falhar 'compose.yaml invalido.' }
docker compose pull;                if ($LASTEXITCODE -ne 0) { Falhar 'Falha ao baixar imagens.' }
docker compose up -d;               if ($LASTEXITCODE -ne 0) { Falhar 'Falha ao iniciar servicos (porta em uso? altere 3307/3308).' }

# Passo 14 - aguardar healthy
foreach ($svc in 'principal', 'replica') {
    $id = (docker compose ps -q $svc)
    for ($i = 0; $i -lt 60; $i++) {
        $estado = docker inspect --format '{{.State.Health.Status}}' $id
        if ($estado -eq 'healthy') { break }
        Start-Sleep -Seconds 5
    }
    if ($estado -ne 'healthy') { Falhar "$svc nao ficou healthy. Veja: docker compose logs $svc" }
    Write-Host "$svc healthy" -ForegroundColor Green
}

function Invoke-Sql($servico, $sql) {
    $sql | docker compose exec -T -e "MYSQL_PWD=$rootPwd" $servico mysql -uroot
    if ($LASTEXITCODE -ne 0) { Falhar "SQL falhou em $servico" }
}

# Passo 14 - parametros
$query = 'SELECT @@server_id, @@gtid_mode, @@enforce_gtid_consistency, @@log_bin;'
Write-Host '--- principal'; Invoke-Sql 'principal' $query
Write-Host '--- replica';   Invoke-Sql 'replica'   $query

# Passo 16 - usuario de replicacao no principal
Invoke-Sql 'principal' @'
CREATE USER IF NOT EXISTS 'repl'@'%' IDENTIFIED BY 'repl_lab_2026';
ALTER USER 'repl'@'%' IDENTIFIED BY 'repl_lab_2026';
GRANT REPLICATION SLAVE ON *.* TO 'repl'@'%';
SHOW GRANTS FOR 'repl'@'%';
'@

# Passo 18 - configurar a replica apenas na primeira vez (canal salvo no volume)
$canais = docker compose exec -T -e "MYSQL_PWD=$rootPwd" replica mysql -uroot -N -s `
    -e 'SELECT COUNT(*) FROM performance_schema.replication_connection_configuration;'
if ($LASTEXITCODE -ne 0) { Falhar 'Nao foi possivel consultar a replica.' }

if ([int]($canais | Select-Object -First 1) -eq 0) {
    Write-Host 'Configurando canal de replicacao (primeira execucao)...'
    Invoke-Sql 'replica' @'
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='principal',
  SOURCE_PORT=3306,
  SOURCE_USER='repl',
  SOURCE_PASSWORD='repl_lab_2026',
  SOURCE_AUTO_POSITION=1,
  GET_SOURCE_PUBLIC_KEY=1;
START REPLICA;
SET PERSIST read_only = ON;
SET PERSIST super_read_only = ON;
'@
} else {
    Write-Host 'Canal ja configurado; CHANGE REPLICATION SOURCE nao sera repetido.' -ForegroundColor Yellow
}

# Passo 19 - estado da replicacao
Start-Sleep -Seconds 3
Write-Host '--- SHOW REPLICA STATUS'
docker compose exec -T -e "MYSQL_PWD=$rootPwd" replica mysql -uroot -e 'SHOW REPLICA STATUS\G' |
    Select-String 'Replica_IO_Running:|Replica_SQL_Running:|Last_IO_Error:|Last_SQL_Error:|Auto_Position|Seconds_Behind_Source'

Write-Host "`nPronto. Continue no Passo 20 (criar tabela e inserir registro no principal)." -ForegroundColor Green
