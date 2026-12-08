// Minimal ZeroMQ REQ client in C++ that talks to the Python REP server in
// ../hello_reqrep.py.
//
//   python hello_reqrep.py server            # terminal 1 (repo root, venv active)
//   ./cpp/build/hello_client                 # terminal 2
//   ./cpp/build/hello_client tcp://host:5555 # or pick another endpoint
//
// The Python server answers "hello #N" with "world #N". It splits each request
// on '#', so every request must contain one.

#include <zmq.hpp>

#include <iostream>
#include <string>

int main(int argc, char* argv[]) {
    const std::string endpoint = argc > 1 ? argv[1] : "tcp://127.0.0.1:5555";
    constexpr int kCount = 5;

    try {
        const auto [major, minor, patch] = zmq::version();
        std::cout << "[c++ client] libzmq " << major << '.' << minor << '.' << patch
                  << ", connecting to " << endpoint << '\n';

        zmq::context_t ctx;
        zmq::socket_t sock(ctx, zmq::socket_type::req);
        sock.set(zmq::sockopt::rcvtimeo, 3000);  // fail instead of hanging if no server
        sock.set(zmq::sockopt::linger, 0);
        sock.connect(endpoint);

        for (int i = 0; i < kCount; ++i) {
            // Send from a std::string: zmq::buffer("literal") would include the '\0'.
            const std::string request = "hello #" + std::to_string(i);
            if (!sock.send(zmq::buffer(request), zmq::send_flags::none)) {
                std::cerr << "send would block\n";
                return 1;
            }

            zmq::message_t reply;
            // A timeout comes back as an empty result, not an exception.
            if (!sock.recv(reply, zmq::recv_flags::none)) {
                std::cerr << "timed out waiting for a reply; is the server running?\n";
                return 1;
            }
            std::cout << "[c++ client] got  '" << reply.to_string() << "'\n";
        }

        std::cout << "OK: " << kCount << " round trips with " << endpoint << '\n';
        return 0;
    } catch (const zmq::error_t& e) {
        std::cerr << "zmq error: " << e.what() << '\n';
        return 1;
    }
}
