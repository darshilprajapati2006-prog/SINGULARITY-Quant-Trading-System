#ifndef ORDER_BOOK_HPP
#define ORDER_BOOK_HPP

#include "Order.hpp"

#include <map>
#include <deque>
#include <memory>
#include <string>
#include <functional>
#include <vector>

class OrderBook {
private:
    // Highest buy price gets priority.
    std::map<double, std::deque<std::shared_ptr<Order>>,
             std::greater<double>> buy_book;

    // Lowest sell price gets priority.
    std::map<double, std::deque<std::shared_ptr<Order>>> sell_book;

public:
    void add_order(const std::shared_ptr<Order>& order);

    bool cancel_order(const std::string& order_id);

    std::shared_ptr<Order> find_order(
        const std::string& order_id
    ) const;

    std::shared_ptr<Order> best_bid() const;

    std::shared_ptr<Order> best_ask() const;

    bool empty() const;

    // Return all remaining orders.
    std::vector<std::shared_ptr<Order>> get_open_orders() const;
};

#endif