%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       26/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.0                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Este script realiza a extração dos sinais gerados pelo controlador a partir do objeto
% SimulationOutput do Simulink e exibe a resposta do sistema, o sinal de controle e o
% sinal de erro, juntamente com as referências necessárias para análise visual.
%------------------------------------------------------------------------------------------------


%------------------------------------------------------------------------------------------------
% Extração dos Dados do Objeto SimulationOutput
%------------------------------------------------------------------------------------------------
t = out.tout;            %Vetor de tempo
y = out.sim_y;           %Resposta do sistema
u = out.sim_u;           %Sinal de controle
e = out.sim_erro;        %Sinal de erro


%------------------------------------------------------------------------------------------------
% Criação da Figura Principal
%------------------------------------------------------------------------------------------------
figure;


%------------------------------------------------------------------------------------------------
% Subplot: Resposta do Sistema
%------------------------------------------------------------------------------------------------
subplot(3,1,1);
plot(t, y, 'LineWidth', 1.6, 'Color', [0 0.45 0.74]); %Curva da saída
hold on;
plot(t, ones(size(t)), '--k', 'LineWidth', 1.2); %Referência unitária
hold off;

grid on;
title('Resposta do Sistema');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('y(t)', 'Ref = 1 - Sinal Step', 'Location', 'best');


%------------------------------------------------------------------------------------------------
% Subplot: Sinal de Controle Aplicado ao Sistema
%------------------------------------------------------------------------------------------------
subplot(3,1,2);
plot(t, u, 'LineWidth', 1.6, 'Color', [0.85 0.33 0.10]); %Controle aplicado

grid on;
title('Sinal de Controle');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('u(t)');


%------------------------------------------------------------------------------------------------
% Subplot: Sinal de Erro entre Saída e Referência
%------------------------------------------------------------------------------------------------
subplot(3,1,3);
plot(t, e, 'LineWidth', 1.6, 'Color', [0.90 0 0]); %Erro do sistema
hold on;
plot(t, zeros(size(t)), '--k', 'LineWidth', 1.2); %Linha zero (erro desejado)
hold off;

grid on;
title('Sinal de Erro');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('e(t)', 'Sinal desejado', 'Location', 'best');
