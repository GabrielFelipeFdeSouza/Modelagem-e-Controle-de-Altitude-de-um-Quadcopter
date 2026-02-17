%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       27/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.0                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Algoritmo de análise de desempenho do sinal de erro. Calcula métricas
% clássicas como RMSE, IAE, ISE e ITAE para avaliação da performance.
% Vetores já devem estar carregados no workspace.
%------------------------------------------------------------------------------------------------


%------------------------------------------------------------------------------------------------
% Verificação das Variáveis Necessárias no Workspace
%------------------------------------------------------------------------------------------------
if ~exist('e', 'var') || ~exist('t', 'var')
    error('ERRO: As variáveis "e" (erro) e "t" (tempo) precisam estar no Workspace.');
end

% Garantir que são vetores coluna
e = e(:);
t = t(:);


%------------------------------------------------------------------------------------------------
% Cálculo das Métricas de Performance (RMSE, IAE, ISE, ITAE)
%------------------------------------------------------------------------------------------------
rmse_val = sqrt(mean(e.^2));         % RMSE – raiz da média quadrática do erro
iae_val  = trapz(t, abs(e));         % IAE  – integral do erro absoluto
ise_val  = trapz(t, e.^2);           % ISE  – integral do erro quadrático
itae_val = trapz(t, t .* abs(e));    % ITAE – integral ponderada pelo tempo do erro absoluto


%------------------------------------------------------------------------------------------------
% Exibição das Métricas em Formato de Tabela
%------------------------------------------------------------------------------------------------
fprintf('\n--------------------------------------------------\n');
fprintf(' MÉTRICAS DE PERFORMANCE DO SINAL DE ERRO \n');
fprintf('--------------------------------------------------\n');
fprintf('| Métrica | Valor Calculado \t|\n');
fprintf('|---------|---------------------|\n');
fprintf('| RMSE    | %.4f \t\t|\n', rmse_val);
fprintf('| IAE     | %.4f \t\t|\n', iae_val);
fprintf('| ISE     | %.4f \t\t|\n', ise_val);
fprintf('| ITAE    | %.4f \t\t|\n', itae_val);
fprintf('--------------------------------------------------\n');


%------------------------------------------------------------------------------------------------
% Análise Automática Simples do Erro
%------------------------------------------------------------------------------------------------
if ise_val > (1.5 * iae_val)
    disp('DICA: O ISE está alto em relação ao IAE. Verifique possível overshoot (picos grandes).');
else
    disp('DICA: Erro distribuído uniformemente ao longo do tempo.');
end
