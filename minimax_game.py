import math


# ---------------- Sample Game Tree ----------------
# Leaf node values
leaf_values = [3, 5, 6, 9, 1, 2, 0, -1]

node_counter_minimax = 0
node_counter_alphabeta = 0


# ---------------- MINIMAX ----------------
def minimax(depth, index, maximizing_player):

    global node_counter_minimax
    node_counter_minimax += 1

    # If leaf node
    if depth == 3:
        return leaf_values[index]

    if maximizing_player:
        return max(
            minimax(depth + 1, index * 2, False),
            minimax(depth + 1, index * 2 + 1, False)
        )
    else:
        return min(
            minimax(depth + 1, index * 2, True),
            minimax(depth + 1, index * 2 + 1, True)
        )


# ---------------- ALPHA-BETA ----------------
def alpha_beta(depth, index, alpha, beta, maximizing_player):

    global node_counter_alphabeta
    node_counter_alphabeta += 1

    # If leaf node
    if depth == 3:
        return leaf_values[index]

    if maximizing_player:

        value = -math.inf

        for i in range(2):
            value = max(value,
                        alpha_beta(depth + 1,
                                   index * 2 + i,
                                   alpha,
                                   beta,
                                   False))

            alpha = max(alpha, value)

            # Prune
            if beta <= alpha:
                break

        return value

    else:

        value = math.inf

        for i in range(2):
            value = min(value,
                        alpha_beta(depth + 1,
                                   index * 2 + i,
                                   alpha,
                                   beta,
                                   True))

            beta = min(beta, value)

            # Prune
            if beta <= alpha:
                break

        return value


# ---------------- MAIN ----------------
if __name__ == "__main__":

    print("Leaf Values:", leaf_values)

    # Run Minimax
    optimal_value_minimax = minimax(0, 0, True)
    print("\nMinimax Optimal Value:", optimal_value_minimax)
    print("Minimax Nodes Explored:", node_counter_minimax)

    # Run Alpha-Beta
    optimal_value_ab = alpha_beta(0, 0, -math.inf, math.inf, True)
    print("\nAlpha-Beta Optimal Value:", optimal_value_ab)
    print("Alpha-Beta Nodes Explored:", node_counter_alphabeta)