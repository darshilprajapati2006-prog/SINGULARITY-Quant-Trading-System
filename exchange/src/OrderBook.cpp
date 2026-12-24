
#include "OrderBook.hpp"

#include <algorithm>

// Add an order to the appropriate side of the book.
void OrderBook::add_order(const std::shared_ptr<Order>& order) {

    if (!order || order->remaining_quantity <= 0) {
        return;
    }

    if (order->side == Side::BUY) {
        buy_book[order->price].push_back(order);
    } else {
        sell_book[order->price].push_back(order);
    }
}

// Cancel an active order using its unique ID.
bool OrderBook::cancel_order(const std::string& order_id) {

    // Search in the buy book.
    for (auto level = buy_book.begin(); level != buy_book.end(); ++level) {

        auto& orders = level->second;

        auto it = std::find_if(
            orders.begin(),
            orders.end(),
            [&order_id](const std::shared_ptr<Order>& order) {
                return order && order->order_id == order_id;
            }
        );

        if (it != orders.end()) {
            orders.erase(it);

            if (orders.empty()) {
                buy_book.erase(level);
            }

            return true;
        }
    }

    // Search in the sell book.
    for (auto level = sell_book.begin(); level != sell_book.end(); ++level) {

        auto& orders = level->second;

        auto it = std::find_if(
            orders.begin(),
            orders.end(),
            [&order_id](const std::shared_ptr<Order>& order) {
                return order && order->order_id == order_id;
            }
        );

        if (it != orders.end()) {
            orders.erase(it);

            if (orders.empty()) {
                sell_book.erase(level);
            }

            return true;
        }
    }

    return false;
}

// Find an active order using its unique ID.
std::shared_ptr<Order> OrderBook::find_order(
    const std::string& order_id
) const {

    // Search in the buy book.
    for (const auto& level : buy_book) {
        for (const auto& order : level.second) {

            if (order && order->order_id == order_id) {
                return order;
            }
        }
    }

    // Search in the sell book.
    for (const auto& level : sell_book) {
        for (const auto& order : level.second) {

            if (order && order->order_id == order_id) {
                return order;
            }
        }
    }

    return nullptr;
}

// Return the highest-priced active buy order.
std::shared_ptr<Order> OrderBook::best_bid() const {

    if (buy_book.empty() || buy_book.begin()->second.empty()) {
        return nullptr;
    }

    return buy_book.begin()->second.front();
}

// Return the lowest-priced active sell order.
std::shared_ptr<Order> OrderBook::best_ask() const {

    if (sell_book.empty() || sell_book.begin()->second.empty()) {
        return nullptr;
    }

    return sell_book.begin()->second.front();
}

// Check whether both sides of the book are empty.
bool OrderBook::empty() const {

    return buy_book.empty() && sell_book.empty();
}

// Return all remaining orders in price-time priority.
std::vector<std::shared_ptr<Order>> OrderBook::get_open_orders() const {

    std::vector<std::shared_ptr<Order>> open_orders;

    // BUY orders: highest price first, FIFO within each price level.
    for (const auto& level : buy_book) {
        for (const auto& order : level.second) {

            if (order && order->remaining_quantity > 0) {
                open_orders.push_back(order);
            }
        }
    }

    // SELL orders: lowest price first, FIFO within each price level.
    for (const auto& level : sell_book) {
        for (const auto& order : level.second) {

            if (order && order->remaining_quantity > 0) {
                open_orders.push_back(order);
            }
        }
    }

    return open_orders;
}
