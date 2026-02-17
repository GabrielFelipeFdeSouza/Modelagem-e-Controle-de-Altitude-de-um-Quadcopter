%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       24/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.0                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Algoritmo de analise da estabilidade do sistema usando o método do diagrama de bode.
%------------------------------------------------------------------------------------------------

%------------------------------------------------------------------------------------------------
% DEFINIÇÃO DA FUNÇÃO DE TRANSFERÊNCIA
%------------------------------------------------------------------------------------------------
clear; clc; close all;

% Coeficientes
num = [0.0008984, 1.802e-5, 0.006794, -3.071e-5, 6.514e-5];
den = [1, 0.4112, 0.5021, 0.189, 0.0195];

sys = tf(num, den);

%------------------------------------------------------------------------------------------------
% CÁLCULO DAS MARGENS E ESTABILIDADE
%------------------------------------------------------------------------------------------------

% 'allmargin' é mais robusto que 'margin' para sistemas complexos
S = allmargin(sys);

% Extraindo dados principais
gainMargin  = S.GainMargin(1);
phaseMargin = S.PhaseMargin(1);
wcg         = S.GMFrequency(1);
wcp         = S.PMFrequency(1);

% Conversão para dB
if isinf(gainMargin)
    GM_dB = Inf;
else
    GM_dB = 20*log10(gainMargin);
end

% Checagem de estabilidade pela malha fechada
sys_cl = feedback(sys, 1);
closedLoopPoles = pole(sys_cl);
isStable_Math = all(real(closedLoopPoles) < 0);

% Texto visual
if isStable_Math
    statusText  = 'ESTÁVEL';
    statusColor = [0, 0.6, 0];
else
    statusText  = 'INSTÁVEL';
    statusColor = [0.8, 0, 0];
end

%------------------------------------------------------------------------------------------------
% PLOTAGEM DO DIAGRAMA DE BODE
%------------------------------------------------------------------------------------------------
figure('Name', 'Analise de Estabilidade via Bode', 'Color', 'w');

margin(sys);
grid on;

% Obtendo eixos para customização
hAx = findall(gcf, 'type', 'axes');

% Adicionando linhas verticais nas frequências importantes
for i = 1:length(hAx)
    ax = hAx(i);
    hold(ax, 'on');

    if ~isnan(wcp) && wcp > 0
        xline(ax, wcp, '--r', 'LineWidth', 1.5, 'Label', 'Wcp');
    end
    
    if ~isnan(wcg) && wcg > 0
        xline(ax, wcg, '--b', 'LineWidth', 1.5, 'Label', 'Wcg');
    end
end

%------------------------------------------------------------------------------------------------
% ANOTAÇÕES GRÁFICAS
%------------------------------------------------------------------------------------------------
infoStr = {sprintf('\\bfStatus: %s', statusText), ...
           sprintf('\\rmGM: %.2f dB', GM_dB), ...
           sprintf('PM: %.2f°', phaseMargin), ...
           sprintf('Wcp: %.3f rad/s', wcp), ...
           sprintf('Wcg: %.3f rad/s', wcg)};

annotation('textbox', [0.15 0.8 0.25 0.13], ...
           'String', infoStr, ...
           'FitBoxToText', 'on', ...
           'BackgroundColor', 'white', ...
           'EdgeColor', statusColor, ...
           'LineWidth', 2, ...
           'Color', 'k', ...
           'FontSize', 10);

%------------------------------------------------------------------------------------------------
% LOG NO CONSOLE
%------------------------------------------------------------------------------------------------
fprintf('\n==============================================\n');
fprintf(' ANÁLISE DE ESTABILIDADE (Malha Fechada)\n');
fprintf('==============================================\n');
fprintf(' Função de Transferência em Malha Aberta analisada.\n\n');
fprintf(' %-25s : %.4f rad/s\n', 'Freq. Cruzamento Fase (Wcp)', wcp);
fprintf(' %-25s : %.4f rad/s\n', 'Freq. Cruzamento Ganho (Wcg)', wcg);
fprintf('----------------------------------------------\n');
fprintf(' %-25s : %.2f dB\n', 'Margem de Ganho (GM)', GM_dB);
fprintf(' %-25s : %.2f graus\n', 'Margem de Fase (PM)', phaseMargin);
fprintf('----------------------------------------------\n');

if isStable_Math
    fprintf(' >>> CONCLUSÃO: SISTEMA %s <<<\n', statusText);
    fprintf(' (Polos de malha fechada estão todos no SPE)\n');
else
    fprintf(' >>> CONCLUSÃO: SISTEMA %s <<<\n', statusText);
    fprintf(' (Existem polos de malha fechada no SPD ou eixo imag.)\n');
end

fprintf('==============================================\n');
