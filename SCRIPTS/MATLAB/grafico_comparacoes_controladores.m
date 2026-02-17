%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       02/12/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.1                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Este script realiza a comparação entre as respostas do controlador PID e do controlador SMC,
% incluindo saída do sistema, sinal de controle e sinal de erro. Ele assume que os vetores
% t, y, u, e (PID) e t_smc, y_smc, u_smc, e_smc (SMC) já estão carregados no workspace.
%------------------------------------------------------------------------------------------------


%------------------------------------------------------------------------------------------------
% Ajuste do Tempo (normalização para iniciar em zero)
%------------------------------------------------------------------------------------------------
t_pid_ajustado = t - t(1);
t_smc_ajustado = t_smc - t_smc(1);


%------------------------------------------------------------------------------------------------
% Configuração da Figura e Cores
%------------------------------------------------------------------------------------------------
figure;

cor_pid = [0 0.45 0.74]; %Azul MATLAB padrão
cor_smc = [0.85 0.33 0.10]; %Laranja MATLAB padrão
cor_ref = [0 0 0]; %Preto


%------------------------------------------------------------------------------------------------
% Subplot: Resposta do Sistema (y)
%------------------------------------------------------------------------------------------------
subplot(3,1,1);
plot(t_pid_ajustado, y, 'LineWidth', 1.6, 'Color', cor_pid, 'DisplayName', 'PID: y(t)');
hold on;
plot(t_smc_ajustado, y_smc, 'LineWidth', 1.6, 'Color', cor_smc, 'LineStyle', '--', 'DisplayName', 'SMC: y(t)');

plot([min(t_pid_ajustado(1), t_smc_ajustado(1)) ...
      max(t_pid_ajustado(end), t_smc_ajustado(end))], ...
      [1 1], 'Color', cor_ref, 'LineStyle', ':', 'LineWidth', 1.5, ...
      'DisplayName', 'Referência (Step = 1)');

hold off;
grid on;
title('Comparação da Resposta do Sistema: PID vs SMC');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('Location', 'best');


%------------------------------------------------------------------------------------------------
% Subplot: Sinal de Controle (u)
%------------------------------------------------------------------------------------------------
subplot(3,1,2);
plot(t_pid_ajustado, u, 'LineWidth', 1.6, 'Color', cor_pid, 'DisplayName', 'PID: u(t)');
hold on;
plot(t_smc_ajustado, u_smc, 'LineWidth', 1.6, 'Color', cor_smc, 'LineStyle', '--', 'DisplayName', 'SMC: u(t)');
hold off;

grid on;
title('Comparação do Sinal de Controle: PID vs SMC');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('Location', 'best');


%------------------------------------------------------------------------------------------------
% Subplot: Sinal de Erro (e)
%------------------------------------------------------------------------------------------------
subplot(3,1,3);
plot(t_pid_ajustado, e, 'LineWidth', 1.6, 'Color', cor_pid, 'DisplayName', 'PID: e(t)');
hold on;
plot(t_smc_ajustado, e_smc, 'LineWidth', 1.6, 'Color', cor_smc, 'LineStyle', '--', 'DisplayName', 'SMC: e(t)');

plot([min(t_pid_ajustado(1), t_smc_ajustado(1)) ...
      max(t_pid_ajustado(end), t_smc_ajustado(end))], ...
      [0 0], 'Color', cor_ref, 'LineStyle', ':', 'LineWidth', 1.5, ...
      'DisplayName', 'Erro Desejado (e = 0)');

hold off;

grid on;
title('Comparação do Sinal de Erro: PID vs SMC');
xlabel('Tempo (s)');
ylabel('Amplitude');
legend('Location', 'best');
