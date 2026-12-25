
#ifndef ORDER_HPP
#define ORDER_HPP

#include <string>
#include <cstdint>

enum class OrderType {
    LIMIT,
    MARKET
};

enum class Side {
    BUY,
    SELL
};

struct Order {
    std::string order_id;
    OrderType order_type;
    Side side;

    double price;
    int quantity;
    int remaining_quantity;

    std::uint64_t timestamp;

    Order(
        const std::string& id,
        OrderType type,
        Side order_side,
        double order_price,
        int order_quantity,
        std::uint64_t arrival_time
    );
};

#endif
