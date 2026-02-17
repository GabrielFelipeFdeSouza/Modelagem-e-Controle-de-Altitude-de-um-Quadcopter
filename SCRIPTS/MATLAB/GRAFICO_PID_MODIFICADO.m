%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       24/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.0                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Este script extrai os sinais do objeto SimulationOutput gerado no Simulink e realiza a
% visualização da resposta do sistema, do sinal de controle e do sinal de erro do modelo
% modificado. Inclui também as referências desejadas para comparação direta.
%------------------------------------------------------------------------------------------------


%------------------------------------------------------------------------------------------------
% Extração dos Dados do Objeto SimulationOutput
%------------------------------------------------------------------------------------------------
t = out.tout;           %Vetor de tempo
y = out.simout;         %Resposta do sistema
u = out.controlout;     %Sinal de controle
e = out.erroout;        %Sinal de erro


%------------------------------------------------------------------------------------------------
% Criação da Figura e Plotagem dos Resultados
%------------------------------------------------------------------------------------------------
figure;


%------------------------------------------------------------------------------------------------
% Subplot: Resposta do Sistema
%------------------------------------------------------------------------------------------------
subplot(3,1,1);
plot(t, y, 'LineWidth', 1.6, 'Color', [0 0.45 0.74]); %Azul MATLAB
hold on;

plot(t, ones(size(t)), '--k', 'LineWidth', 1.2); %Referência: Step = 1
hold off;

grid on;
title('Resposta do Sistema Modificado');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('y(t)', 'Ref = 1 - Sinal Step', 'Location', 'best');


%------------------------------------------------------------------------------------------------
% Subplot: Sinal de Controle
%------------------------------------------------------------------------------------------------
subplot(3,1,2);
plot(t, u, 'LineWidth', 1.6, 'Color', [0.85 0.33 0.10]); %Laranja MATLAB

grid on;
title('Sinal de Controle Modificado');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('u(t)');


%------------------------------------------------------------------------------------------------
% Subplot: Sinal de Erro
%------------------------------------------------------------------------------------------------
subplot(3,1,3);
plot(t, e, 'LineWidth', 1.6, 'Color', [0.90 0 0]); %Vermelho
hold on;

plot(t, zeros(size(t)), '--k', 'LineWidth', 1.2); %Linha de referência: e = 0
hold off;

grid on;
title('Sinal de Erro Modificado');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('e(t)', 'Sinal desejado', 'Location', 'best');
