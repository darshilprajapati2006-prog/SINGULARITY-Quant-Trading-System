
#include "MatchingEngine.hpp"

#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

int main(int argc, char* argv[]) {

    // Input file path.
    std::string input_file = "orders.txt";

    if (argc > 1) {
        input_file = argv[1];
    }

    std::ifstream file(input_file);

    if (!file.is_open()) {
        std::cerr << "Error: Unable to open input file: "
                  << input_file << "\n";
        return 1;
    }

    MatchingEngine engine;

    std::string line;
    int line_number = 0;

    while (std::getline(file, line)) {

        line_number++;

        // Ignore empty lines.
        if (line.find_first_not_of(" \t\r\n") == std::string::npos) {
            continue;
        }

        std::istringstream iss(line);

        char command;

        if (!(iss >> command)) {
            continue;
        }

        // Process cancellation command.
        if (command == 'X') {

            std::string order_id;

            if (!(iss >> order_id)) {
                std::cerr << "Invalid cancellation at line "
                          << line_number << "\n";
                continue;
            }

            engine.cancel_order(order_id);
        }

        // Process limit or market order.
        else if (command == 'L' || command == 'M') {

            std::string order_id;
            char side_char;
            double price;
            int quantity;

            if (!(iss >> order_id >> side_char >> price >> quantity)) {
                std::cerr << "Invalid order at line "
                          << line_number << "\n";
                continue;
            }

            Side side;

            if (side_char == 'B') {
                side = Side::BUY;
            }
            else if (side_char == 'S') {
                side = Side::SELL;
            }
            else {
                std::cerr << "Invalid side at line "
                          << line_number << "\n";
                continue;
            }

            OrderType type =
                (command == 'L')
                ? OrderType::LIMIT
                : OrderType::MARKET;

            engine.submit_order(
                order_id,
                type,
                side,
                price,
                quantity
            );
        }

        else {
            std::cerr << "Unknown command at line "
                      << line_number << "\n";
        }
    }

    file.close();

    // Display all remaining open orders.
    engine.display_order_book();

    return 0;
}
