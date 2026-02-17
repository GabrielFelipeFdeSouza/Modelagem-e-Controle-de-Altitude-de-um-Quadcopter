%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       22/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.0                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Script para definição do sistema em malha aberta, análise no domínio
% temporal e obtenção do diagrama de Bode no domínio da frequência.
%------------------------------------------------------------------------------------------------


%------------------------------------------------------------------------------------------------
% Definição do Sistema em Malha Aberta G(s)
%------------------------------------------------------------------------------------------------
clear; clc; close all;

num = [0.0008984, 1.802e-5, 0.006794, -3.071e-5, 6.514e-5]; % Numerador
den = [1, 0.4112, 0.5021, 0.189, 0.0195]; %Denominador

G = tf(num, den); %Objeto de transferência


%------------------------------------------------------------------------------------------------
% Domínio Temporal – Resposta ao Degrau em Malha Aberta
%------------------------------------------------------------------------------------------------
figure('Name', 'Resposta Temporal', 'Color', 'w');

step(G, 100000); %Degrau unitário

grid on;
title('Resposta ao Degrau - Malha Aberta G(s)');
xlabel('Tempo (s)');
ylabel('Amplitude');

legend('Saída y(t) de G(s)', 'Location', 'SouthEast');


%------------------------------------------------------------------------------------------------
% Domínio da Frequência – Diagrama de Bode em Malha Aberta
%------------------------------------------------------------------------------------------------
figure('Name', 'Resposta em Frequencia', 'Color', 'w');

h = bodeplot(G); %Diagrama de Bode

grid on;
title('Diagrama de Bode - Malha Aberta G(s)');
legend('Resposta em Frequência de G(s)');

opts = getoptions(h); %Ajustes opcionais
opts.PhaseMatching = 'on';
opts.PhaseMatchingValue = 0;
setoptions(h, opts);
