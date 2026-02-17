%------------------------------------------------------------------------------------------------
%| Autores: Gabriel de Souza, Gustavo da Fonseca, Gustavo Gonçalves e Thiago Málaga             |
%| Professor Orientador: Prof. Dr. Willian Nunes                                                |
%| Data:       27/11/2025                  Ultima modificação: 03/12/2025                       |
%| Versão:     1.0                                                                              |
%| Universidade Tecnológica Federal do Paraná - Campus Apucarana - Dept. Eng. Computação - 2025 |
%------------------------------------------------------------------------------------------------
% Este script realiza a otimização dos parâmetros do controlador SMC aplicado ao drone,
% ajustando automaticamente Lambda, K, Phi e Ki com base em critérios de velocidade de subida,
% suavidade de controle, limite de overshoot e precisão em regime permanente.
%------------------------------------------------------------------------------------------------


%================================================================================================
% FUNÇÃO PRINCIPAL: OTIMIZAÇÃO SMC
%================================================================================================
function otimizacao_smc_drone_tuning()
    clear; clc; close all;

    %------------------------------------------------------------------------------------------------
    % PAINEL DE CONTROLE DE RESPOSTA (CONFIGURAÇÃO DO USUÁRIO)
    %------------------------------------------------------------------------------------------------
    
    model_name = 'diagrama_MF_SMC_NOMINAL_TESTE_COEFICIENTES';      % Nome do modelo Simulink
    
    % Objetivos e pesos de desempenho
    PESO_VELOCIDADE   = 150;                                        % Velocidade de resposta
    PESO_SUAVIDADE    = 0.2;                                        % Suavidade do controle
    LIMITE_OVERSHOOT  = 1.05;                                       % Teto permitido para overshoot
    
    % Chute inicial dos parâmetros [Lambda, K, Phi, Ki]
    x0 = [10, 400, 30, 25];                                          % Ajuste inicial agressivo


    %------------------------------------------------------------------------------------------------
    % CONFIGURAÇÃO DO ALGORITMO DE OTIMIZAÇÃO
    %------------------------------------------------------------------------------------------------
    fprintf('Iniciando Otimização de Alta Performance...\n');
    fprintf('Alvo: Máxima velocidade respeitando teto de %.2f\n', LIMITE_OVERSHOOT);

    options = optimset('Display','iter', 'TolFun', 1e-4, 'MaxIter', 75);

    funcao_custo = @(x) calcular_custo_customizado(x, model_name, ...
        PESO_VELOCIDADE, PESO_SUAVIDADE, LIMITE_OVERSHOOT);


    %------------------------------------------------------------------------------------------------
    % EXECUÇÃO DO MÉTODO DE OTIMIZAÇÃO (NELDER-MEAD)
    %------------------------------------------------------------------------------------------------
    [x_otimo, custo_final] = fminsearch(funcao_custo, x0, options);


    %------------------------------------------------------------------------------------------------
    % EXIBIÇÃO DOS RESULTADOS OBTIDOS
    %------------------------------------------------------------------------------------------------
    fprintf('\n--- RESULTADOS FINAIS ---\n');
    fprintf('Lambda (Convergência): %.4f\n', abs(x_otimo(1)));
    fprintf('K (Ganho de Força):    %.4f\n', abs(x_otimo(2)));
    fprintf('Phi (Amortecimento):   %.4f\n', abs(x_otimo(3)));
    fprintf('Ki (Correção Final):   %.4f\n', abs(x_otimo(4)));

    calcular_custo_customizado(x_otimo, model_name, ...
        PESO_VELOCIDADE, PESO_SUAVIDADE, LIMITE_OVERSHOOT, true);
end



%================================================================================================
% FUNÇÃO DE CUSTO CUSTOMIZADA
%================================================================================================
function J = calcular_custo_customizado(params, model_name, w_vel, w_suave, lim_over, plotar)
    if nargin < 6, plotar = false; end

    %------------------------------------------------------------------------------------------------
    % PREPARAÇÃO DAS VARIÁVEIS PARA A SIMULAÇÃO
    %------------------------------------------------------------------------------------------------
    var_lambda = abs(params(1));
    var_K      = abs(params(2));
    var_phi    = max(abs(params(3)), 0.1);               % Evita divisão por zero
    var_Ki     = abs(params(4));

    try
        %------------------------------------------------------------------------------------------------
        % CONFIGURAÇÃO DA SIMULAÇÃO
        %------------------------------------------------------------------------------------------------
        in = Simulink.SimulationInput(model_name);
        in = in.setVariable('var_lambda', var_lambda);
        in = in.setVariable('var_K',      var_K);
        in = in.setVariable('var_phi',    var_phi);
        in = in.setVariable('var_Ki',     var_Ki);

        out = sim(in);

        % Extração dos dados
        if isprop(out, 'sim_y')
            y = out.sim_y; 
            u = out.sim_u;
        else
            y = out.yout{1}.Values.Data;
            u = out.yout{2}.Values.Data;
        end

        dt   = 0.01;
        time = (0:length(y)-1)' * dt;


        %------------------------------------------------------------------------------------------------
        % CÁLCULO DOS TERMOS DE CUSTO
        %------------------------------------------------------------------------------------------------
        ref  = 1;
        erro = ref - y;

        % Custo de velocidade (ITAE)
        J_velocidade = sum(abs(erro) .* (time + 1));

        % Custo de vibração (derivada do controle)
        d_u     = diff(u);
        J_vibra = sum(d_u.^2);

        % Penalidade por overshoot
        max_y = max(y);
        if max_y > lim_over
            J_overshoot = (max_y - lim_over) * 1e6;
        else
            J_overshoot = 0;
        end

        % Penalidade em regime permanente
        erro_final = mean(abs(erro(end-50:end)));
        J_precisao = erro_final * 5000;


        %------------------------------------------------------------------------------------------------
        % NOTA FINAL DO CUSTO
        %------------------------------------------------------------------------------------------------
        J = (w_vel * J_velocidade) + ...
            (w_suave * J_vibra)   + ...
            J_overshoot           + ...
            J_precisao;


        %------------------------------------------------------------------------------------------------
        % PLOTAGEM FINAL (OPCIONAL)
        %------------------------------------------------------------------------------------------------
        if plotar
            figure('Name', 'Resultado Otimizado', 'Color', 'w');

            % Resposta do sistema
            subplot(2,1,1);
            plot(time, y, 'LineWidth', 2, 'Color', [0 0.4470 0.7410]); hold on;
            yline(1,       'r--', 'Referência (1.0 m)', 'LineWidth', 1.5);
            yline(lim_over,'g:',  'Limite Overshoot',  'LineWidth', 1.5);
            title('Resposta de Posição (Altitude)');
            ylabel('Altura (m)');
            grid on; 
            ylim([0 lim_over + 0.1]);
            legend('Drone', 'Target', 'Limite', 'Location', 'SouthEast');

            % Esforço de controle
            subplot(2,1,2);
            plot(time(1:end-1), u(1:end-1), 'Color', [0.8500 0.3250 0.0980]);
            title('Esforço de Controle (PWM/Força)');
            ylabel('U');
            xlabel('Tempo (s)');
            grid on;
        end

    catch
        % Em caso de erro numérico, retorna custo gigante
        J = 1e9;
    end
end
